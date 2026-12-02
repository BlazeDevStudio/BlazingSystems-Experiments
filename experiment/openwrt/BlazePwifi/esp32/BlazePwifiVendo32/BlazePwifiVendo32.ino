#include <WiFi.h>
#include <WebServer.h>
#include <HTTPClient.h>
#include <Preferences.h>
#include <LittleFS.h>
#include <psa/crypto.h>
#include <esp_system.h>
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

struct Config {
  String ssid, pass, server, key, id, apPass;
  int coinPin=27, insertLedPin=2, relayPin=26;
  bool coinActiveLow=true, relayActiveHigh=true, ledActiveHigh=true;
  uint16_t coinDebounceMs=40, pulseGroupMs=400;
};

struct LegacyPendingRecord {
  uint32_t magic;
  uint8_t pulses;
  char nonce[17];
  char target[33];
  uint32_t checksum;
};

static const uint32_t LEGACY_PENDING_MAGIC=0x42504332;
BpPendingSequence pendingSequenceState;
Config cfg;
Preferences prefs;
WebServer web(80);
bool insertMode=false, pendingReady=false, fsReady=false;
bool controllerEnabled=true, coinEnabled=true, relayEnabled=true, ledEnabled=true, setupApOn=false;
static constexpr bool kControllerReceiptDispositionEnabled=false; // CORE/QA event-bound receipt contract not yet approved.
bool runCoinActiveLow=true, runRelayActiveHigh=true, runLedActiveHigh=true;
uint32_t lastPoll=0, lastEdge=0, lastSend=0, configuredApSince=0;
uint8_t pendingPulses=0;
int runCoinPin=27, runLedPin=2, runRelayPin=26, maxWifiRetries=6, wifiFailures=0, remoteRevision=0;
uint16_t runDebounceMs=40, runPulseGroupMs=400;
String activeTarget, pendingTarget, pendingNonce, setupApName;
CoinPulseCapture coinPulseCapture;
bool coinCapturePersistenceFault=false;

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

bool isOriginalEsp32Gpio(int pin){
  // Standard ESP32 output-capable GPIO domain; excludes package holes and input-only 34..39.
  return (pin>=0&&pin<=19)||(pin>=21&&pin<=23)||(pin>=25&&pin<=27)||(pin>=32&&pin<=33);
}

bool validRuntimePins(int coinPin,int relayPin,int ledPin){
  if(!isOriginalEsp32Gpio(coinPin)||!isOriginalEsp32Gpio(relayPin)||!isOriginalEsp32Gpio(ledPin)) return false;
  if(coinPin<0||coinPin>33||relayPin<0||relayPin>33||ledPin<0||ledPin>33) return false;
  if((coinPin>=6&&coinPin<=11)||(relayPin>=6&&relayPin<=11)||(ledPin>=6&&ledPin<=11)) return false;
  // GPIO1/TX and GPIO3/RX are UART0 defaults used by Serial.begin; reserve every runtime role.
  if(coinPin==1||coinPin==3||relayPin==1||relayPin==3||ledPin==1||ledPin==3) return false;
  // Original ESP32 strapping pins: GPIO0/2/5/12/15. Keep coin/relay off all straps;
  // GPIO2 remains the existing LED-only default and is not physically qualified.
  if(coinPin==0||coinPin==2||coinPin==5||coinPin==12||coinPin==15||
     relayPin==0||relayPin==2||relayPin==5||relayPin==12||relayPin==15||
     ledPin==0||ledPin==5||ledPin==12||ledPin==15) return false;
  return coinPin!=relayPin && coinPin!=ledPin && relayPin!=ledPin;
}
BLAZE_COIN_CAPTURE_ISR_ATTR void coinPulseIsr() {
  coinPulseCapture.recordFromIsr(millis(), runDebounceMs);
}

String hexDigest(const String &s){
  unsigned char out[32]; char buf[65];
  size_t digestLength=0;
  if(psa_crypto_init()!=PSA_SUCCESS) return "";
  if(psa_hash_compute(PSA_ALG_SHA_256,
       reinterpret_cast<const uint8_t *>(s.c_str()),s.length(),
       out,sizeof(out),&digestLength)!=PSA_SUCCESS ||
     digestLength!=sizeof(out)) return "";
  for(size_t i=0;i<sizeof(out);i++) sprintf(buf+i*2,"%02x",out[i]);
  buf[64]=0; return String(buf);
}

String freshNonce(){
  char b[17];
  snprintf(b,sizeof(b),"%08lx%08lx",(unsigned long)esp_random(),(unsigned long)esp_random());
  return String(b);
}

String esc(const String &s){
  String o;
  for(size_t i=0;i<s.length();i++){
    char c=s[i];
    if(isalnum((unsigned char)c)||c=='-'||c=='_'||c=='.') o+=c;
    else { char b[4]; snprintf(b,sizeof(b),"%%%02X",(unsigned char)c); o+=b; }
  }
  return o;
}

uint32_t legacyPendingChecksum(const LegacyPendingRecord &r){
  const uint8_t *p=(const uint8_t*)&r; uint32_t h=2166136261UL;
  for(size_t i=0;i<offsetof(LegacyPendingRecord,checksum);i++){ h^=p[i]; h*=16777619UL; }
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
    LegacyPendingRecord old{}; size_t n=f.readBytes((char*)&old,sizeof(old)); f.close();
    if(n!=sizeof(old) || old.magic!=LEGACY_PENDING_MAGIC || old.pulses==0 ||
       old.pulses>20 || old.checksum!=legacyPendingChecksum(old) ||
       !bp_pending_sequence_hex_token(old.nonce,8,16) ||
       !bp_pending_sequence_hex_token(old.target,8,32)) return false;
    bp_pending_sequence_init(&state); legacy=true;
    return bp_pending_sequence_reserve(&state,old.pulses,old.nonce,old.target);
  }
  f.close(); return false;
}

bool persistPendingSequence(const BpPendingSequence &state){
  if(!fsReady || !bp_pending_sequence_valid(&state)) return false;
  File f=LittleFS.open("/pending.new","w"); if(!f) return false;
  size_t n=f.write((const uint8_t*)&state,sizeof(state)); f.flush(); f.close();
  if(n!=sizeof(state)){ LittleFS.remove("/pending.new"); return false; }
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
  if(!fsReady || pendingPulses==0 || pendingNonce.isEmpty() || pendingTarget.isEmpty()) return false;
  BpPendingSequence next=pendingSequenceState;
  if(!bp_pending_sequence_reserve(&next,pendingPulses,pendingNonce.c_str(),pendingTarget.c_str())) return false;
  return persistPendingSequence(next);
}

bool loadPending(){
  BpPendingSequence r{}; bool legacy=false; const char *chosen=nullptr;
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
  if(strcmp(chosen,"/pending.dat")!=0){ LittleFS.remove("/pending.dat"); LittleFS.rename(chosen,"/pending.dat"); }
  if(legacy && !persistPendingSequence(r)) return false;
  Serial.println("Recovered unacknowledged coin event from flash.");
  return true;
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

/* Preferences returns uint32_t; clamp before narrowing so corrupt NVS
 * values cannot wrap into zero/short pulse timing. */
uint16_t boundedTimingMs(uint32_t raw,uint16_t minimum,uint16_t maximum){
  if(raw<minimum) return minimum;
  if(raw>maximum) return maximum;
  return (uint16_t)raw;
}

bool parseBoundedTimingMs(const char *text,uint16_t minimum,uint16_t maximum,uint16_t *result){
  if (text == nullptr || result == nullptr || minimum > maximum || *text == '\0') return false;
  uint32_t value = 0;
  for (const char *cursor = text; *cursor != '\0'; ++cursor) {
    if (*cursor < '0' || *cursor > '9') return false;
    const uint32_t digit = static_cast<uint32_t>(*cursor - '0');
    if (value > (0xFFFFFFFFUL - digit) / 10UL) return false;
    value = value * 10UL + digit;
  }
  if (value < minimum || value > maximum) return false;
  *result = static_cast<uint16_t>(value);
  return true;
}

void loadConfig(){
  prefs.begin("blazevendo",false);
  cfg.ssid=prefs.getString("ssid","");
  cfg.pass=prefs.getString("pass","");
  cfg.server=prefs.getString("server","10.0.0.1");
  cfg.key=prefs.getString("key","");
  cfg.id=prefs.getString("id","vendo-01");
  cfg.apPass=prefs.getString("appass","");
  cfg.coinPin=prefs.getInt("coinpin",27);
  cfg.insertLedPin=prefs.getInt("ledpin",2);
  cfg.relayPin=prefs.getInt("relaypin",26);
  cfg.coinActiveLow=prefs.getBool("coinlow",true);
  cfg.relayActiveHigh=prefs.getBool("relayhi",true);
  cfg.ledActiveHigh=prefs.getBool("ledhi",true);
  cfg.coinDebounceMs=boundedTimingMs(prefs.getUInt("debounce",40),1,2000);
  cfg.pulseGroupMs=boundedTimingMs(prefs.getUInt("groupms",400),10,10000);
  if(cfg.apPass.length()<8){
    char b[17]; snprintf(b,sizeof(b),"%08lX%08lX",(unsigned long)esp_random(),(unsigned long)esp_random());
    cfg.apPass=String(b); prefs.putString("appass",cfg.apPass);
  }
}

bool saveConfig(const Config &candidate){
  // Persist only the staged candidate; activate it in RAM after every write succeeds.
  // Preferences writes are sequential, so a failure can still leave partial NVS state.
  if(prefs.putString("ssid",candidate.ssid)==0) return false;
  if(prefs.putString("pass",candidate.pass)==0) return false;
  if(prefs.putString("server",candidate.server)==0) return false;
  if(prefs.putString("key",candidate.key)==0) return false;
  if(prefs.putString("id",candidate.id)==0) return false;
  if(prefs.putInt("coinpin",candidate.coinPin)==0) return false;
  if(prefs.putInt("ledpin",candidate.insertLedPin)==0) return false;
  if(prefs.putInt("relaypin",candidate.relayPin)==0) return false;
  if(prefs.putBool("coinlow",candidate.coinActiveLow)==0) return false;
  if(prefs.putBool("relayhi",candidate.relayActiveHigh)==0) return false;
  if(prefs.putBool("ledhi",candidate.ledActiveHigh)==0) return false;
  if(prefs.putUInt("debounce",candidate.coinDebounceMs)==0) return false;
  if(prefs.putUInt("groupms",candidate.pulseGroupMs)==0) return false;
  return true;
}

String jsonString(const String &r,const String &k){
  String n="\""+k+"\":\""; int p=r.indexOf(n); if(p<0) return "";
  p+=n.length(); int e=r.indexOf('"',p); if(e<0) return ""; return r.substring(p,e);
}
bool jsonTrue(const String &r,const String &k){ return r.indexOf("\""+k+"\":1")>=0 || r.indexOf("\""+k+"\":true")>=0; }
int jsonInt(const String &r,const String &k,int def){
  String n="\""+k+"\":"; int p=r.indexOf(n); if(p<0) return def; p+=n.length();
  while(p<(int)r.length() && r[p]==' ') p++;
  int e=p; if(e<(int)r.length() && r[e]=='-') e++;
  while(e<(int)r.length() && isDigit(r[e])) e++;
  if(e==p || (e==p+1 && r[p]=='-')) return def;
  return r.substring(p,e).toInt();
}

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

String signedBody(const String &action,const String &pulses,const String &target,const String &forcedNonce=""){
  String n=forcedNonce.length()?forcedNonce:freshNonce();
  String base=cfg.key+"|"+action+"|"+cfg.id+"|"+n+"|"+pulses+"|"+target+"|"+cfg.key;
  const String digest=hexDigest(base);
  if(digest.isEmpty()) return "";
  return "action="+action+"&id="+esc(cfg.id)+"&nonce="+n+"&pulses="+pulses+"&target="+esc(target)+"&sig="+digest;
}

String post(const String &action,const String &pulses="0",const String &target="",const String &forcedNonce=""){
  // Discovery-only transport until CORE/QA approve event-bound receipt/disposition.
  if(strcmp(action.c_str(),"register")!=0 && strcmp(action.c_str(),"poll")!=0){
    return "";
  }
  if(WiFi.status()!=WL_CONNECTED) return "";
  const String body=signedBody(action,pulses,target,forcedNonce);
  if(body.isEmpty()) return "";
  WiFiClient client; HTTPClient h;
  String url="http://"+cfg.server+":4455/cgi-bin/vendo";
  if(!h.begin(client,url)) return "";
  h.setTimeout(3500); h.addHeader("Content-Type","application/x-www-form-urlencoded");
  int code=h.POST(body);
  String r=code>0?h.getString():""; h.end(); return r;
}

void writeLogical(int pin,bool on,bool activeHigh){ digitalWrite(pin,(on==activeHigh)?HIGH:LOW); }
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
  if(setupApName.isEmpty()) setupApName="BlazePwifi-Vendo32-"+String((uint32_t)(ESP.getEfuseMac() & 0xffffffffULL),HEX);
  WiFi.mode(WIFI_AP_STA); WiFi.softAP(setupApName.c_str(),cfg.apPass.c_str()); setupApOn=true; configuredApSince=millis();
  Serial.println("BlazePwifi ESP32 setup AP: "+setupApName); Serial.println("Setup code: "+cfg.apPass);
}

bool verifyWifi(const String &ssid,const String &pass){
  if(ssid.isEmpty()) return false;
  WiFi.disconnect(); delay(150); WiFi.begin(ssid.c_str(),pass.c_str());
  uint32_t t=millis(); while(WiFi.status()!=WL_CONNECTED && millis()-t<12000){delay(250);}
  return WiFi.status()==WL_CONNECTED;
}

void setupPortal(){
  startSetupAp();
  web.on("/",[](){
    String h="<meta name=viewport content='width=device-width'><h2>BlazePwifi ESP32 Vendo</h2><form method=POST action=/save>"
      "SSID <input name=s value='"+cfg.ssid+"'><br>WiFi credential <input name=p type=password><br>"
      "Server <input name=server value='"+cfg.server+"'><br>Controller key <input name=k type=password><br>"
      "ID <input name=id value='"+cfg.id+"'><br>Coin GPIO <input name=coin value='"+String(cfg.coinPin)+"'><br>"
      "LED GPIO <input name=led value='"+String(cfg.insertLedPin)+"'><br>Relay GPIO <input name=relay value='"+String(cfg.relayPin)+"'><br>"
      "Debounce ms <input name=db value='"+String(cfg.coinDebounceMs)+"'><br>Pulse group ms <input name=pg value='"+String(cfg.pulseGroupMs)+"'><br>"
      "Coin active low <input name=cl value='"+String(cfg.coinActiveLow?1:0)+"'><br>"
      "Relay active high <input name=rh value='"+String(cfg.relayActiveHigh?1:0)+"'><br>"
      "LED active high <input name=lh value='"+String(cfg.ledActiveHigh?1:0)+"'><br><button>Save & reboot</button></form>";
    web.send(200,"text/html",h);
  });
  web.on("/save",HTTP_POST,[](){
    String newSsid=web.arg("s"), newPass=web.arg("p").length()?web.arg("p"):cfg.pass;
    const String debounceText=web.arg("db");
    const String pulseGroupText=web.arg("pg");
    uint16_t newDebounceMs=0, newPulseGroupMs=0;
    if (!parseBoundedTimingMs(debounceText.c_str(), 1, 2000, &newDebounceMs) ||
        !parseBoundedTimingMs(pulseGroupText.c_str(), 10, 10000, &newPulseGroupMs)) {
      web.send(400,"text/plain","Timing values must be whole decimal milliseconds (debounce 1..2000; pulse group 10..10000). Settings were NOT saved.");
      return;
    }
    int coinPin=0,ledPin=0,relayPin=0;
    if(!parseGpioNumber(web.arg("coin").c_str(),33,coinPin) ||
       !parseGpioNumber(web.arg("led").c_str(),33,ledPin) ||
       !parseGpioNumber(web.arg("relay").c_str(),33,relayPin) ||
       !validRuntimePins(coinPin,relayPin,ledPin)){
      web.send(400,"text/plain","GPIO values must be whole decimal pins with a safe ESP32 coin/relay/LED role map. Settings were NOT saved.");
      return;
    }
    if(!verifyWifi(newSsid,newPass)){
      web.send(400,"text/plain","Wi-Fi verification failed. Settings were NOT saved. Setup mode remains active.");
      if(!cfg.ssid.isEmpty()) WiFi.begin(cfg.ssid.c_str(),cfg.pass.c_str());
      startSetupAp(); return;
    }
    Config candidate=cfg;
    candidate.ssid=newSsid; candidate.pass=newPass; candidate.server=web.arg("server"); if(web.arg("k").length()) candidate.key=web.arg("k"); candidate.id=web.arg("id");
    candidate.coinPin=coinPin; candidate.insertLedPin=ledPin; candidate.relayPin=relayPin;
    candidate.coinDebounceMs=newDebounceMs; candidate.pulseGroupMs=newPulseGroupMs;
    candidate.coinActiveLow=web.arg("cl")!="0"; candidate.relayActiveHigh=web.arg("rh")!="0"; candidate.ledActiveHigh=web.arg("lh")!="0";
    if(!saveConfig(candidate)){
      denyRemoteControl();
      WiFi.disconnect();
      if(!cfg.ssid.isEmpty()) WiFi.begin(cfg.ssid.c_str(),cfg.pass.c_str());
      startSetupAp();
      web.send(500,"text/plain","NVS write failed. Previous in-memory settings were retained; persisted keys may be partially updated. Controller remains disabled. Check NVS before retrying.");
      return;
    }
    cfg=candidate;
    web.send(200,"text/plain","Wi-Fi verified and settings saved. Rebooting..."); delay(700); ESP.restart();
  });
  web.begin(); configuredApSince=millis();
}

void connectSta(){
  if(cfg.ssid.isEmpty()) return;
  WiFi.begin(cfg.ssid.c_str(),cfg.pass.c_str());
  uint32_t t=millis();
  while(WiFi.status()!=WL_CONNECTED && millis()-t<12000){ delay(250); }
  if(WiFi.status()==WL_CONNECTED){ wifiFailures=0; (void)post("register");
    denyRemoteControl(); }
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
  Serial.begin(115200); loadConfig();
  fsReady=LittleFS.begin(false);
  if(fsReady && !loadPending()){
    fsReady=false;
    Serial.println("CRITICAL: Vendo sequence journal is corrupt; coin relay will stay disabled.");
  } else if(!fsReady) Serial.println("CRITICAL: LittleFS unavailable; relay remains disabled.");
  if(!validRuntimePins(cfg.coinPin,cfg.relayPin,cfg.insertLedPin) || !runtimePinConfigValid){
    runtimePinConfigValid=false;
    Serial.println("CRITICAL: stored GPIO tuple is invalid; using safe pin defaults in RAM and keeping coin admission denied.");
    cfg.coinPin=27;cfg.insertLedPin=2;cfg.relayPin=26;
  }
  runCoinPin=cfg.coinPin; runLedPin=cfg.insertLedPin; runRelayPin=cfg.relayPin;
  runCoinActiveLow=cfg.coinActiveLow; runRelayActiveHigh=cfg.relayActiveHigh; runLedActiveHigh=cfg.ledActiveHigh;
  runDebounceMs=cfg.coinDebounceMs; runPulseGroupMs=cfg.pulseGroupMs;
  configureRuntimePins(runCoinPin,runRelayPin,runLedPin);
  denyRemoteControl();
  if(!runtimePinConfigValid){
    failClosedCoinCapture("CRITICAL: stored GPIO configuration invalid; coin interrupt not attached; admission disabled.");
  } else if (!coinPulseCapture.begin(runCoinPin, runCoinActiveLow ? FALLING : RISING, coinPulseIsr)) {
    failClosedCoinCapture("CRITICAL: coin interrupt pin or handler is invalid; admission disabled.");
  }
  setupPortal(); connectSta();
}

void loop(){
  processCapturedCoinPulses();
  web.handleClient();
  processCapturedCoinPulses();

  if(WiFi.status()!=WL_CONNECTED && !cfg.ssid.isEmpty() && millis()-lastPoll>8000){
    WiFi.disconnect(); WiFi.begin(cfg.ssid.c_str(),cfg.pass.c_str()); wifiFailures++; lastPoll=millis();
    if(wifiFailures>=maxWifiRetries) startSetupAp();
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

  if(pendingPulses && !pendingReady && millis()-lastEdge>runPulseGroupMs){ pendingReady=true; lastSend=0; applyOutputs(); }
  // Preserved pending evidence is not authorization to submit or credit it.
  if(kControllerReceiptDispositionEnabled && controllerEnabled && coinEnabled && insertMode && pendingPulses && pendingReady && WiFi.status()==WL_CONNECTED && (lastSend==0 || millis()-lastSend>900)){
    String r=post("coin",String(pendingPulses),pendingTarget,pendingNonce); lastSend=millis();
    if(r.indexOf("\"ok\":true")>=0){ clearPending(true); applyOutputs(); }
    else if(r.indexOf("coin window expired")>=0 || r.indexOf("coin target mismatch")>=0 ||
            r.indexOf("no active coin window")>=0 || r.indexOf("another vendo selected")>=0){
      clearPending(false); applyOutputs();
    }
  }
  if(setupApOn && !cfg.ssid.isEmpty() && WiFi.status()==WL_CONNECTED && millis()-configuredApSince>600000UL){ WiFi.softAPdisconnect(true); setupApOn=false; }
  delay(2);
}
