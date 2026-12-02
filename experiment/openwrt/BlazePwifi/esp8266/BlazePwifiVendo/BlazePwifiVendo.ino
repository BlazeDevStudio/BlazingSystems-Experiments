#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>
#include <ESP8266HTTPClient.h>
#include <EEPROM.h>
#include <LittleFS.h>
#include <bearssl/bearssl_hash.h>
#include <v060_pending_sequence.h>
#include "CoinPulseCapture.h"
#include "CoinPulseQuarantine.h"
#ifdef writeLogical
#error "GPIO writer macro override: writeLogical must remain a function"
#endif
#ifdef digitalWrite
#error "GPIO writer macro override: digitalWrite must remain a function"
#endif
#ifdef pinMode
#error "GPIO writer macro override: pinMode must remain a function"
#endif

struct ConfigV1 {
  uint32_t magic;
  char ssid[33];
  char pass[65];
  char server[64];
  char key[65];
  char id[33];
  uint8_t coinPin;
  uint8_t insertLedPin;
  uint8_t relayPin;
  uint8_t coinActiveLow;
};

struct Config {
  uint32_t magic;
  char ssid[33];
  char pass[65];
  char server[64];
  char key[65];
  char id[33];
  char apPass[17];
  uint8_t coinPin;
  uint8_t insertLedPin;
  uint8_t relayPin;
  uint8_t coinActiveLow;
};

Config cfg;
ESP8266WebServer web(80);
const uint32_t MAGIC_V1=0x42505731;
const uint32_t MAGIC=0x42505732;

bool insertMode=false;
bool controllerEnabled=true, coinEnabled=true, relayEnabled=true, ledEnabled=true, setupApOn=false;
static constexpr bool kControllerReceiptDispositionEnabled=false; // CORE/QA event-bound receipt contract not yet approved.
bool runCoinActiveLow=true, runRelayActiveHigh=true, runLedActiveHigh=true;
uint32_t lastPoll=0, lastEdge=0, lastSend=0, configuredApSince=0;
uint8_t pendingPulses=0;
bool pendingReady=false, fsReady=false;
int runCoinPin=4, runLedPin=14, runRelayPin=5, maxWifiRetries=6, wifiFailures=0, remoteRevision=0;
uint16_t runDebounceMs=40, runPulseGroupMs=400;
String activeTarget, pendingTarget, pendingNonce, setupApName;
CoinPulseCapture coinPulseCapture;
bool coinCapturePersistenceFault=false;

struct LegacyPendingRecord {
  uint32_t magic;
  uint8_t pulses;
  char nonce[17];
  char target[33];
  uint32_t checksum;
};
const uint32_t LEGACY_PENDING_MAGIC=0x42504331;
BpPendingSequence pendingSequenceState;

bool runtimePinConfigValid=true;

bool parseGpioNumber(const char *text,int maximum,int &value){
  if(!text || !*text || maximum<0) return false;
  int parsed=0;
  for(const char *cursor=text;*cursor;++cursor){
    if(*cursor<'0'||*cursor>'9') return false;
    int digit=*cursor-'0';
    if(parsed>maximum/10 || (parsed==maximum/10 && digit>maximum%10)) return false;
    parsed=parsed*10+digit;
  }
  value=parsed;
  return true;
}

bool validRuntimePins(int coinPin,int relayPin,int ledPin){
  if(coinPin<0||coinPin>16||relayPin<0||relayPin>16||ledPin<0||ledPin>16) return false;
  if((coinPin>=6&&coinPin<=11)||(relayPin>=6&&relayPin<=11)||(ledPin>=6&&ledPin<=11)) return false;
  // ESP8266 ROM samples GPIO0/GPIO2/GPIO15 at reset; no runtime role may load these straps.
  if(coinPin==0||coinPin==2||coinPin==15||relayPin==0||relayPin==2||relayPin==15||ledPin==0||ledPin==2||ledPin==15) return false;
  // Serial.begin(115200) reserves UART0 GPIO1/TX and GPIO3/RX for diagnostics/programming.
  if(coinPin==1||coinPin==3||relayPin==1||relayPin==3||ledPin==1||ledPin==3) return false;
  // The coin input uses INPUT_PULLUP; ESP8266 GPIO16 does not provide that mode.
  if(coinPin==16) return false;
  return coinPin!=relayPin && coinPin!=ledPin && relayPin!=ledPin;
}
BLAZE_COIN_CAPTURE_ISR_ATTR void coinPulseIsr() {
  coinPulseCapture.recordFromIsr(millis(), runDebounceMs);
}

String hexDigest(const String &s){
  br_sha256_context c; uint8_t out[32]; char buf[65];
  br_sha256_init(&c); br_sha256_update(&c,s.c_str(),s.length()); br_sha256_out(&c,out);
  for(int i=0;i<32;i++) sprintf(buf+i*2,"%02x",out[i]); buf[64]=0; return String(buf);
}

String freshNonce(){
  char b[17]; uint32_t a=ESP.random(),c=micros();
  sprintf(b,"%08lx%08lx",(unsigned long)a,(unsigned long)c); return String(b);
}

uint32_t legacyPendingChecksum(const LegacyPendingRecord &r){
  const uint8_t *p=(const uint8_t*)&r; uint32_t h=2166136261UL;
  for(size_t i=0;i<offsetof(LegacyPendingRecord,checksum);i++){h^=p[i];h*=16777619UL;}
  return h;
}

bool readPendingFile(const char *path, BpPendingSequence &state, bool &legacy){
  if(!fsReady || !LittleFS.exists(path)) return false;
  File f=LittleFS.open(path,"r"); if(!f) return false;
  size_t size=f.size();
  if(size==sizeof(state)){
    size_t n=f.readBytes((char*)&state,sizeof(state)); f.close(); legacy=false;
    return n==sizeof(state) && bp_pending_sequence_valid(&state);
  }
  if(size==sizeof(LegacyPendingRecord)){
    LegacyPendingRecord old; memset(&old,0,sizeof(old));
    size_t n=f.readBytes((char*)&old,sizeof(old)); f.close();
    if(n!=sizeof(old) || old.magic!=LEGACY_PENDING_MAGIC || old.pulses==0 ||
       old.pulses>20 || old.checksum!=legacyPendingChecksum(old) ||
       !bp_pending_sequence_hex_token(old.nonce,8,16) ||
       !bp_pending_sequence_hex_token(old.target,8,32)) return false;
    bp_pending_sequence_init(&state);
    legacy=true;
    return bp_pending_sequence_reserve(&state,old.pulses,old.nonce,old.target);
  }
  f.close(); return false;
}

bool persistPendingSequence(const BpPendingSequence &state){
  if(!fsReady || !bp_pending_sequence_valid(&state)) return false;
  File f=LittleFS.open("/pending.new","w"); if(!f) return false;
  size_t n=f.write((const uint8_t*)&state,sizeof(state)); f.flush(); f.close();
  if(n!=sizeof(state)){LittleFS.remove("/pending.new");return false;}
  LittleFS.remove("/pending.bak");
  if(LittleFS.exists("/pending.dat")) LittleFS.rename("/pending.dat","/pending.bak");
  if(!LittleFS.rename("/pending.new","/pending.dat")){
    if(LittleFS.exists("/pending.bak")) LittleFS.rename("/pending.bak","/pending.dat");
    return false;
  }
  LittleFS.remove("/pending.bak");
  pendingSequenceState=state;
  return true;
}

bool savePending(){
  if(!fsReady || pendingPulses==0 || !pendingNonce.length() || !pendingTarget.length()) return false;
  BpPendingSequence next=pendingSequenceState;
  if(!bp_pending_sequence_reserve(&next,pendingPulses,pendingNonce.c_str(),pendingTarget.c_str())) return false;
  return persistPendingSequence(next);
}

bool loadPending(){
  if(!fsReady) return false;
  BpPendingSequence r; bool legacy=false;
  const char *chosen=nullptr;
  bool any=LittleFS.exists("/pending.dat") || LittleFS.exists("/pending.new") || LittleFS.exists("/pending.bak");
  if(readPendingFile("/pending.dat",r,legacy)) chosen="/pending.dat";
  else if(readPendingFile("/pending.new",r,legacy)) chosen="/pending.new";
  else if(readPendingFile("/pending.bak",r,legacy)) chosen="/pending.bak";
  if(!chosen){
    if(any) return false;
    bp_pending_sequence_init(&pendingSequenceState);
    return persistPendingSequence(pendingSequenceState);
  }
  pendingSequenceState=r;
  pendingPulses=r.pulses; pendingNonce=String(r.nonce); pendingTarget=String(r.target);
  pendingReady=r.sequence!=0; lastSend=0;
  if(strcmp(chosen,"/pending.dat")!=0){
    LittleFS.remove("/pending.dat"); LittleFS.rename(chosen,"/pending.dat");
  }
  if(legacy && !persistPendingSequence(r)) return false;
  Serial.println("Recovered unacknowledged coin event from flash.");
  return true;
}

void initPendingStore(){
  fsReady=LittleFS.begin();
  if(!fsReady){
    Serial.println("LittleFS mount failed; preserving Vendo journal and disabling coin relay.");
  }
  if(fsReady && !loadPending()){
    fsReady=false;
    Serial.println("CRITICAL: Vendo sequence journal is corrupt; coin relay will stay disabled.");
  } else if(!fsReady) Serial.println("CRITICAL: coin journal unavailable; coin relay will stay disabled.");
}

String esc(const String &s){
  String o;
  for(unsigned i=0;i<s.length();i++){
    char c=s[i];
    if(isalnum(c)||c=='-'||c=='_'||c=='.') o+=c;
    else {char b[4];sprintf(b,"%%%02X",(unsigned char)c);o+=b;}
  }
  return o;
}

void makeSetupPassword(){
  uint32_t a=ESP.random(), b=ESP.random();
  snprintf(cfg.apPass,sizeof(cfg.apPass),"%08lX%08lX",(unsigned long)a,(unsigned long)b);
}

void defaults(){
  memset(&cfg,0,sizeof(cfg)); cfg.magic=MAGIC;
  strcpy(cfg.server,"10.0.0.1"); strcpy(cfg.id,"vendo-01");
  cfg.coinPin=4; cfg.insertLedPin=14; cfg.relayPin=5; cfg.coinActiveLow=1;
  makeSetupPassword();
}

void saveCfg(){ EEPROM.put(0,cfg); EEPROM.commit(); }

void loadCfg(){
  EEPROM.begin(sizeof(Config));
  EEPROM.get(0,cfg);
  if(cfg.magic==MAGIC && strlen(cfg.apPass)>=8) return;

  ConfigV1 oldCfg;
  EEPROM.get(0,oldCfg);
  if(oldCfg.magic==MAGIC_V1){
    defaults();
    strlcpy(cfg.ssid,oldCfg.ssid,sizeof(cfg.ssid));
    strlcpy(cfg.pass,oldCfg.pass,sizeof(cfg.pass));
    strlcpy(cfg.server,oldCfg.server,sizeof(cfg.server));
    strlcpy(cfg.key,oldCfg.key,sizeof(cfg.key));
    strlcpy(cfg.id,oldCfg.id,sizeof(cfg.id));
    if(!validRuntimePins(oldCfg.coinPin,oldCfg.relayPin,oldCfg.insertLedPin)){
      runtimePinConfigValid=false;
      Serial.println("CRITICAL: legacy EEPROM GPIO tuple is invalid; preserving the EEPROM image and using safe defaults in RAM.");
      return;
    }
    cfg.coinPin=oldCfg.coinPin;
    cfg.insertLedPin=oldCfg.insertLedPin;
    cfg.relayPin=oldCfg.relayPin;
    cfg.coinActiveLow=oldCfg.coinActiveLow;
    saveCfg();
    Serial.println("Migrated BlazePwifi Vendo v1 configuration.");
    return;
  }

  defaults();
  saveCfg();
}

String jsonString(const String&r,const String&k){
  String needle="\""+k+"\":\""; int p=r.indexOf(needle); if(p<0)return "";
  p+=needle.length(); int e=r.indexOf('\"',p); if(e<0)return ""; return r.substring(p,e);
}

bool jsonTrue(const String&r,const String&k){
  return r.indexOf("\""+k+"\":1")>=0 || r.indexOf("\""+k+"\":true")>=0;
}
int jsonInt(const String&r,const String&k,int def){
  String needle="\""+k+"\":"; int p=r.indexOf(needle); if(p<0)return def; p+=needle.length();
  while(p<(int)r.length() && r[p]==' ')p++;
  int e=p; if(e<(int)r.length() && r[e]=='-')e++;
  while(e<(int)r.length() && isDigit(r[e]))e++;
  if(e==p || (e==p+1 && r[p]=='-'))return def;
  return r.substring(p,e).toInt();
}

void writeLogical(int pin,bool on,bool activeHigh){ digitalWrite(pin,(on==activeHigh)?HIGH:LOW); }

void configureRuntimePins(int coinPin,int relayPin,int ledPin){
  if(!validRuntimePins(coinPin,relayPin,ledPin)){
    runtimePinConfigValid=false;
    Serial.println("CRITICAL: refusing invalid runtime GPIO tuple before pinMode; outputs remain denied.");
    return;
  }
  if(runLedPin!=ledPin) writeLogical(runLedPin,false,runLedActiveHigh);
  if(runRelayPin!=relayPin) writeLogical(runRelayPin,false,runRelayActiveHigh);
  runCoinPin=coinPin; runRelayPin=relayPin; runLedPin=ledPin;
  // Preload logical OFF before enabling either output driver.
  writeLogical(runRelayPin,false,runRelayActiveHigh);
  writeLogical(runLedPin,false,runLedActiveHigh);
  pinMode(runCoinPin,INPUT_PULLUP); pinMode(runRelayPin,OUTPUT); pinMode(runLedPin,OUTPUT);
  writeLogical(runRelayPin,false,runRelayActiveHigh); writeLogical(runLedPin,false,runLedActiveHigh);
}

// Register/poll bodies are not an authenticated configuration envelope.
// Preserve the compatibility entry point, but fail closed and never apply remote fields.
void applyRemoteConfig(const String &response){
  (void)response;
  denyRemoteControl();
}

String signedBody(const String& action,const String& pulses,const String& target,const String& forcedNonce=""){
  String n=forcedNonce.length()?forcedNonce:freshNonce();
  String base=String(cfg.key)+"|"+action+"|"+cfg.id+"|"+n+"|"+pulses+"|"+target+"|"+cfg.key;
  return "action="+action+"&id="+esc(cfg.id)+"&nonce="+n+"&pulses="+pulses+"&target="+esc(target)+"&sig="+hexDigest(base);
}

String post(const String& action,const String& pulses="0",const String& target="",const String& forcedNonce=""){
  // Discovery-only transport until CORE/QA approve event-bound receipt/disposition.
  if(strcmp(action.c_str(),"register")!=0 && strcmp(action.c_str(),"poll")!=0){
    return "";
  }
  if(WiFi.status()!=WL_CONNECTED) return "";
  WiFiClient client; HTTPClient h;
  String url="http://"+String(cfg.server)+":4455/cgi-bin/vendo";
  if(!h.begin(client,url)) return "";
  h.setTimeout(3500);
  h.addHeader("Content-Type","application/x-www-form-urlencoded");
  int code=h.POST(signedBody(action,pulses,target,forcedNonce));
  String r=code>0?h.getString():""; h.end(); return r;
}

void applyOutputs(){
  bool accepting=controllerEnabled && coinEnabled && insertMode && fsReady && !pendingReady;
  if(ledEnabled) writeLogical(runLedPin,accepting,runLedActiveHigh); else writeLogical(runLedPin,false,runLedActiveHigh);
  if(relayEnabled) writeLogical(runRelayPin,accepting,runRelayActiveHigh); else writeLogical(runRelayPin,false,runRelayActiveHigh);
}

// PHX-HW-177: deny coin and relay actuation until an authenticated CORE contract is approved.
// Pending journal fields are deliberately untouched for later reconciliation.
void denyRemoteControl(){
  controllerEnabled=false;
  coinEnabled=false;
  relayEnabled=false;
  ledEnabled=false;
  insertMode=false;
  activeTarget="";
  applyOutputs();
}

uint64_t coinQuarantineDeviceId() {
#if defined(ESP32)
  return static_cast<uint64_t>(ESP.getEfuseMac());
#else
  return static_cast<uint64_t>(ESP.getChipId());
#endif
}

bool persistCapturedCoinQuarantine(const CoinPulseEvent *events, uint8_t captured,
                                   bool overflow, uint32_t overflowEpoch,
                                   const char *reason) {
  if (!fsReady) return false;
  if (!blaze_coin_quarantine::append(LittleFS, events, captured, overflow,
                                     coinQuarantineDeviceId(), reason)) return false;
  return coinPulseCapture.acknowledge(captured, overflowEpoch);
}

void failClosedCoinCapture(const char *reason) {
  pendingReady=true;
  denyRemoteControl();
  Serial.println(reason);
}

void failClosedCoinCaptureStorage(const char *reason) {
  fsReady=false;
  coinCapturePersistenceFault=true;
  failClosedCoinCapture(reason);
}

void startSetupAp(){
  if(!setupApName.length()) setupApName="BlazePwifi-Vendo-"+String(ESP.getChipId(),HEX);
  WiFi.mode(WIFI_AP_STA); WiFi.softAP(setupApName.c_str(),cfg.apPass); setupApOn=true; configuredApSince=millis();
  Serial.println(); Serial.println("BlazePwifi setup AP: "+setupApName); Serial.println("Setup password: "+String(cfg.apPass));
}

bool verifyWifi(const String&ssid,const String&pass){
  if(!ssid.length())return false;
  WiFi.disconnect(); delay(150); WiFi.begin(ssid.c_str(),pass.c_str());
  uint32_t t=millis(); while(WiFi.status()!=WL_CONNECTED && millis()-t<12000){delay(250);yield();}
  return WiFi.status()==WL_CONNECTED;
}

void setupPortal(){
  startSetupAp();

  web.on("/",[](){
    String h="<meta name=viewport content='width=device-width'><h2>BlazePwifi Vendo</h2>"
      "<p>Setup AP is WPA2 protected. Save changes to reboot.</p>"
      "<form method=POST action=/save>SSID <input name=s value='"+String(cfg.ssid)+"'><br>"
      "Password <input name=p type=password><br>Server <input name=server value='"+String(cfg.server)+"'><br>"
      "Vendo key <input name=k type=password><br>ID <input name=id value='"+String(cfg.id)+"'><br>"
      "Coin GPIO <input name=coin value='"+String(cfg.coinPin)+"'><br>"
      "LED GPIO <input name=led value='"+String(cfg.insertLedPin)+"'><br>"
      "Relay GPIO <input name=relay value='"+String(cfg.relayPin)+"'><br><button>Save & reboot</button></form>"
      "<p>STA: "+WiFi.localIP().toString()+"</p>";
    web.send(200,"text/html",h);
  });

  web.on("/save",HTTP_POST,[](){
    String newSsid=web.arg("s"),newPass=web.arg("p").length()?web.arg("p"):String(cfg.pass);
    int coinPin=0,ledPin=0,relayPin=0;
    if(!parseGpioNumber(web.arg("coin").c_str(),16,coinPin) ||
       !parseGpioNumber(web.arg("led").c_str(),16,ledPin) ||
       !parseGpioNumber(web.arg("relay").c_str(),16,relayPin) ||
       !validRuntimePins(coinPin,relayPin,ledPin)){
      web.send(400,"text/plain","GPIO values must be whole decimal pins with a safe ESP8266 coin/relay/LED role map. Settings were NOT saved.");
      return;
    }
    if(!verifyWifi(newSsid,newPass)){
      web.send(400,"text/plain","Wi-Fi verification failed. Settings were NOT saved. Setup mode remains active.");
      if(strlen(cfg.ssid))WiFi.begin(cfg.ssid,cfg.pass); startSetupAp(); return;
    }
    strlcpy(cfg.ssid,newSsid.c_str(),sizeof(cfg.ssid));strlcpy(cfg.pass,newPass.c_str(),sizeof(cfg.pass));
    strlcpy(cfg.server,web.arg("server").c_str(),sizeof(cfg.server));if(web.arg("k").length())strlcpy(cfg.key,web.arg("k").c_str(),sizeof(cfg.key));strlcpy(cfg.id,web.arg("id").c_str(),sizeof(cfg.id));
    cfg.coinPin=(uint8_t)coinPin;cfg.insertLedPin=(uint8_t)ledPin;cfg.relayPin=(uint8_t)relayPin;
    saveCfg();web.send(200,"text/plain","Wi-Fi verified and settings saved. Rebooting...");delay(700);ESP.restart();
  });
  web.begin();
  configuredApSince=millis();
}

void connectSta(){
  if(!strlen(cfg.ssid))return;
  WiFi.begin(cfg.ssid,cfg.pass);
  uint32_t t=millis();
  while(WiFi.status()!=WL_CONNECTED && millis()-t<12000){delay(250);yield();}
  if(WiFi.status()==WL_CONNECTED){wifiFailures=0;(void)post("register");
    denyRemoteControl();}
}

bool clearPending(bool committed){
  if(!kControllerReceiptDispositionEnabled){
    return false;
  }
  BpPendingSequence next=pendingSequenceState;
  int ok=committed?bp_pending_sequence_commit(&next):bp_pending_sequence_abandon(&next);
  if(!ok || !persistPendingSequence(next)){
    fsReady=false; pendingReady=true;
    Serial.println("CRITICAL: sequence acknowledgment state failed; coin relay disabled.");
    return false;
  }
  pendingPulses=0; pendingReady=false; pendingNonce=""; pendingTarget=""; lastSend=0;
  return true;
}

void processCapturedCoinPulses() {
  if (coinCapturePersistenceFault) return;

  CoinPulseEvent events[CoinPulseCapture::kMaxPulses];
  uint8_t captured=0;
  bool overflow=false;
  uint32_t overflowEpoch=0;
  if (!coinPulseCapture.snapshot(events, CoinPulseCapture::kMaxPulses,
                                 &captured, &overflow, &overflowEpoch)) {
    coinCapturePersistenceFault=true;
    failClosedCoinCapture("CRITICAL: coin pulse queue snapshot failed; events retained in RAM; admission disabled.");
    return;
  }
  if (!captured && !overflow) return;

  if (overflow) {
    if (!persistCapturedCoinQuarantine(events, captured, true, overflowEpoch, "QUEUE_OVERFLOW")) {
      failClosedCoinCaptureStorage("CRITICAL: overflow quarantine append/readback failed; ISR evidence remains queued; relay disabled.");
    } else {
      failClosedCoinCapture("CRITICAL: ISR queue overflow recorded in quarantine; coin admission disabled for manual reconciliation.");
    }
    return;
  }

  uint8_t groups = pendingPulses ? 1 : 0;
  uint32_t previous = lastEdge;
  bool havePrevious = pendingPulses != 0;
  for (uint8_t i=0; i<captured; ++i) {
    if (!havePrevious || (uint32_t)(events[i].atMs - previous) > runPulseGroupMs) ++groups;
    previous=events[i].atMs;
    havePrevious=true;
  }

  // Denied/ambiguous pulses are appended to the bounded local diagnostic log
  // and byte-checked before their RAM queue prefix is acknowledged. This is
  // not a controller receipt or flash power-loss guarantee. A failed append
  // leaves the ISR queue untouched.
  if (pendingReady) {
    if (!persistCapturedCoinQuarantine(events, captured, false, overflowEpoch, "PENDING_AWAITING_DISPOSITION")) {
      failClosedCoinCaptureStorage("CRITICAL: pending-disposition quarantine failed; captured edges remain queued; relay disabled.");
    } else {
      failClosedCoinCapture("CRITICAL: pulse arrived while a prior event awaits reconciliation; new edges quarantined; no credit.");
    }
    return;
  }
  if (!insertMode || !fsReady || !activeTarget.length()) {
    if (!persistCapturedCoinQuarantine(events, captured, false, overflowEpoch, "ADMISSION_DENIED")) {
      failClosedCoinCaptureStorage("CRITICAL: denied-pulse quarantine failed; captured edges remain queued; no credit.");
    } else {
      failClosedCoinCapture("CRITICAL: unexpected pulse while admission denied; local diagnostic record written; no credit.");
    }
    return;
  }
  if (groups > 1) {
    if (!persistCapturedCoinQuarantine(events, captured, false, overflowEpoch, "MULTIPLE_GROUPS")) {
      failClosedCoinCaptureStorage("CRITICAL: multi-group quarantine failed; captured edges remain queued; no credit.");
    } else {
      failClosedCoinCapture("CRITICAL: multiple pulse groups arrived before reconciliation; all captured edges quarantined.");
    }
    return;
  }
  if (pendingPulses > 20 || captured > (20 - pendingPulses)) {
    if (!persistCapturedCoinQuarantine(events, captured, false, overflowEpoch, "PENDING_CAPACITY")) {
      failClosedCoinCaptureStorage("CRITICAL: capacity quarantine failed; captured edges remain queued; no credit.");
    } else {
      failClosedCoinCapture("CRITICAL: captured pulses exceed pending capacity; quarantine recorded; no credit.");
    }
    return;
  }

  const uint8_t previousPendingPulses=pendingPulses;
  const String previousPendingNonce=pendingNonce;
  const String previousPendingTarget=pendingTarget;
  const uint32_t previousLastEdge=lastEdge;
  if (pendingPulses == 0) {
    pendingNonce=freshNonce();
    pendingTarget=activeTarget;
  }
  if (pendingTarget != activeTarget) {
    pendingPulses=previousPendingPulses;
    pendingNonce=previousPendingNonce;
    pendingTarget=previousPendingTarget;
    lastEdge=previousLastEdge;
    if (!persistCapturedCoinQuarantine(events, captured, false, overflowEpoch, "TARGET_CHANGED")) {
      failClosedCoinCaptureStorage("CRITICAL: target-change quarantine failed; captured edges remain queued; no credit.");
    } else {
      failClosedCoinCapture("CRITICAL: captured pulse target changed; quarantine recorded; admission disabled.");
    }
    return;
  }

  pendingPulses=static_cast<uint8_t>(previousPendingPulses + captured);
  lastEdge=events[captured-1].atMs;
  if (!savePending()) {
    pendingPulses=previousPendingPulses;
    pendingNonce=previousPendingNonce;
    pendingTarget=previousPendingTarget;
    lastEdge=previousLastEdge;
    if (!persistCapturedCoinQuarantine(events, captured, false, overflowEpoch, "PENDING_WRITE_FAILED")) {
      failClosedCoinCaptureStorage("CRITICAL: pending journal and quarantine writes failed; captured edges remain queued; relay disabled.");
    } else {
      failClosedCoinCapture("CRITICAL: pending journal write failed; captured edges quarantined; manual reconciliation required.");
    }
    return;
  }

  if (!coinPulseCapture.acknowledge(captured, overflowEpoch)) {
    coinCapturePersistenceFault=true;
    failClosedCoinCapture("CRITICAL: pending journal write returned success but ISR queue acknowledgement failed; no dispatch; manual reconciliation required.");
    return;
  }
}

void setup(){
  Serial.begin(115200); loadCfg(); initPendingStore();
  if(!validRuntimePins(cfg.coinPin,cfg.relayPin,cfg.insertLedPin) || !runtimePinConfigValid){
    runtimePinConfigValid=false;
    Serial.println("CRITICAL: stored GPIO tuple is invalid; using safe pin defaults in RAM and keeping coin admission denied.");
    cfg.coinPin=4;cfg.insertLedPin=14;cfg.relayPin=5;cfg.coinActiveLow=1;
  }
  runCoinPin=cfg.coinPin;runLedPin=cfg.insertLedPin;runRelayPin=cfg.relayPin;runCoinActiveLow=cfg.coinActiveLow;
  configureRuntimePins(runCoinPin,runRelayPin,runLedPin);
  denyRemoteControl();
  if(!runtimePinConfigValid){
    failClosedCoinCapture("CRITICAL: stored GPIO configuration invalid; coin interrupt not attached; admission disabled.");
  } else if (!coinPulseCapture.begin(runCoinPin, runCoinActiveLow ? FALLING : RISING, coinPulseIsr)) {
    failClosedCoinCapture("CRITICAL: coin interrupt pin or handler is invalid; admission disabled.");
  }
  setupPortal();connectSta();
}

void loop(){
  processCapturedCoinPulses();
  web.handleClient();
  processCapturedCoinPulses();

  if(WiFi.status()!=WL_CONNECTED && strlen(cfg.ssid) && millis()-lastPoll>8000){
    WiFi.disconnect();WiFi.begin(cfg.ssid,cfg.pass);wifiFailures++;lastPoll=millis();
    if(wifiFailures>=maxWifiRetries)startSetupAp();
  }

  if(WiFi.status()==WL_CONNECTED && millis()-lastPoll>1500){
    // The idle poll is synchronous. Keep outputs denied before and after it.
    // A denied-window edge latches OFF; it is never credited and is not written to the local diagnostic log.
    if(!insertMode && pendingPulses==0 && !pendingReady){
      wifiFailures=0;
      denyRemoteControl();
      (void)post("poll");
      denyRemoteControl();
      processCapturedCoinPulses();
      lastPoll=millis();
    }
  }

  if(pendingPulses && !pendingReady && millis()-lastEdge>runPulseGroupMs){
    pendingReady=true;
    lastSend=0;
    applyOutputs();
  }

  // Preserved pending evidence is not authorization to submit or credit it.
  if(kControllerReceiptDispositionEnabled && controllerEnabled && coinEnabled && insertMode && pendingPulses && pendingReady && WiFi.status()==WL_CONNECTED && (lastSend==0 || millis()-lastSend>900)){
    String r=post("coin",String(pendingPulses),pendingTarget,pendingNonce);
    lastSend=millis();
    if(r.indexOf("\"ok\":true")>=0){
      clearPending(true);
      applyOutputs();
    } else if(r.indexOf("coin window expired")>=0 || r.indexOf("coin target mismatch")>=0 ||
              r.indexOf("no active coin window")>=0 || r.indexOf("another vendo selected")>=0){
      clearPending(false);
      applyOutputs();
    }
  }

  if(setupApOn && strlen(cfg.ssid) && WiFi.status()==WL_CONNECTED && millis()-configuredApSince>600000UL){
    WiFi.softAPdisconnect(true);setupApOn=false;
  }

  delay(2);
}
