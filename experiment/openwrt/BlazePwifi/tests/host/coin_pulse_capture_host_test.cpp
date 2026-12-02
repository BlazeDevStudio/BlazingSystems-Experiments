#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>

#include <CoinPulseCapture.h>
#include <CoinPulseQuarantine.h>

uint32_t blaze_test_now_ms = 0;
void (*blaze_test_handler)() = nullptr;
bool blaze_test_interrupts_enabled = true;
bool blaze_test_interrupt_pending = false;
int blaze_test_interrupt_override = -2;
int blaze_test_last_detached_interrupt = -999;
int blaze_test_mapping_calls = 0;
int blaze_test_attach_calls = 0;

static CoinPulseCapture *activeCapture = nullptr;
static const uint16_t kDebounceMs = 40;

static void onProbeEdge() {}

static void testSupportedCoinPinMapExact() {
#if defined(ESP8266)
  const int expectedPins[] = {4, 5, 12, 13, 14};
#elif defined(ESP32)
  // Standard ESP32 GPIOs with INPUT_PULLUP; package holes and 34..39 are excluded.
  const int expectedPins[] = {4, 13, 14, 16, 17, 18, 19, 21, 22, 23, 25, 26, 27, 32, 33};
#else
#error "Host pin policy test requires ESP8266 or ESP32"
#endif
  for (int pin = -1; pin <= 40; ++pin) {
    bool expected = false;
    for (size_t i = 0; i < sizeof(expectedPins) / sizeof(expectedPins[0]); ++i) {
      if (expectedPins[i] == pin) expected = true;
    }
    assert(CoinPulseCapture::isSupportedCoinPin(pin) == expected);
  }
}

static void testBeginRejectsInvalidPin() {
  CoinPulseCapture probe;
  blaze_test_handler = nullptr;
  assert(!probe.begin(-1, 1, onProbeEdge));
  assert(blaze_test_handler == nullptr);
}

static void testBeginRejectsNullHandler() {
  CoinPulseCapture probe;
  blaze_test_handler = nullptr;
  assert(!probe.begin(4, 1, nullptr));
  assert(blaze_test_handler == nullptr);
}

static void testBeginRejectsUnmappedInterruptWithoutAttaching() {
  CoinPulseCapture probe;
  blaze_test_handler = nullptr;
  blaze_test_interrupt_override = -1;
  blaze_test_mapping_calls = 0;
  blaze_test_attach_calls = 0;
  assert(!probe.begin(4, 1, onProbeEdge));
  assert(blaze_test_mapping_calls == 1);
  assert(blaze_test_attach_calls == 0);
  assert(blaze_test_handler == nullptr);
  blaze_test_interrupt_override = -2;
}


static void testBeginRejectsBoardInvalidPinsBeforeMapping() {
#if defined(ESP8266)
  const int invalidPins[] = {-1, 0, 1, 2, 3, 6, 11, 15, 16, 17, 255, 256};
#elif defined(ESP32)
  // GPIO20/24/28-31 are not bonded on the standard ESP32 target; GPIO34-39
  // lack the internal pull-up required by this coin input.
  const int invalidPins[] = {-1, 0, 1, 2, 3, 5, 6, 11, 12, 15, 20, 24, 28, 29, 30, 31, 34, 39, 255, 256};
#else
#error "Host pin policy test requires ESP8266 or ESP32"
#endif
  for (size_t i = 0; i < sizeof(invalidPins) / sizeof(invalidPins[0]); ++i) {
    CoinPulseCapture probe;
    blaze_test_handler = nullptr;
    blaze_test_interrupt_override = -2;
    blaze_test_mapping_calls = 0;
    blaze_test_attach_calls = 0;
    assert(!probe.begin(invalidPins[i], 1, onProbeEdge));
    assert(blaze_test_mapping_calls == 0);
    assert(blaze_test_attach_calls == 0);
    assert(blaze_test_handler == nullptr);
  }
}

static void testInvalidReattachPreservesQueuedEdge() {
#if defined(ESP8266)
  const int validPin = 4;
#elif defined(ESP32)
  const int validPin = 27;
#endif
  CoinPulseCapture probe;
  blaze_test_handler = nullptr;
  blaze_test_interrupt_override = -2;
  blaze_test_last_detached_interrupt = -999;
  blaze_test_now_ms = 1000;
  assert(probe.begin(validPin, 1, onProbeEdge));
  probe.recordFromIsr(1000, kDebounceMs);

  blaze_test_mapping_calls = 0;
  blaze_test_attach_calls = 0;
  assert(!probe.begin(256, 1, onProbeEdge));
  assert(blaze_test_mapping_calls == 0);
  assert(blaze_test_attach_calls == 0);
  assert(blaze_test_handler == onProbeEdge);
  assert(blaze_test_last_detached_interrupt == -999);

  CoinPulseEvent events[CoinPulseCapture::kMaxPulses] = {};
  uint8_t count = 0;
  bool overflow = false;
  probe.drain(events, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(!overflow);
  assert(count == 1);
  assert(events[0].atMs == 1000);
}

static void onCoinEdge() {
  assert(activeCapture != nullptr);
  activeCapture->recordFromIsr(millis(), kDebounceMs);
}

static void resetCapture(CoinPulseCapture &target) {
  activeCapture = &target;
  blaze_test_handler = nullptr;
  blaze_test_now_ms = 0;
  blaze_test_interrupt_pending = false;
  blaze_test_interrupts_enabled = true;
  blaze_test_interrupt_override = -2;
  blaze_test_last_detached_interrupt = -999;
  blaze_test_mapping_calls = 0;
  blaze_test_attach_calls = 0;
  assert(target.begin(4, 1, onCoinEdge));
  assert(blaze_test_handler == onCoinEdge);
}

static void fireEdge(uint32_t atMs) {
  assert(blaze_test_handler != nullptr);
  blaze_test_now_ms = atMs;
  blaze_test_handler();
}

static void testValidReattachDoesNotDiscardQueuedEdge() {
#if defined(ESP8266)
  const int firstPin = 4;
  const int secondPin = 5;
#elif defined(ESP32)
  const int firstPin = 27;
  const int secondPin = 25;
#endif
  CoinPulseCapture probe;
  blaze_test_handler = nullptr;
  blaze_test_interrupt_override = -2;
  blaze_test_last_detached_interrupt = -999;
  blaze_test_mapping_calls = 0;
  blaze_test_attach_calls = 0;
  blaze_test_now_ms = 1000;
  assert(probe.begin(firstPin, 1, onProbeEdge));
  probe.recordFromIsr(1000, kDebounceMs);

  const int mappingCallsBefore = blaze_test_mapping_calls;
  const int attachCallsBefore = blaze_test_attach_calls;
  assert(!probe.begin(secondPin, 1, onProbeEdge));
  assert(blaze_test_mapping_calls == mappingCallsBefore);
  assert(blaze_test_attach_calls == attachCallsBefore);
  assert(blaze_test_handler == onProbeEdge);
  assert(blaze_test_last_detached_interrupt == -999);

  CoinPulseEvent events[CoinPulseCapture::kMaxPulses] = {};
  uint8_t count = 0;
  bool overflow = false;
  probe.drain(events, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(!overflow);
  assert(count == 1);
  assert(events[0].atMs == 1000);
}


static void simulateSynchronousPollInterrupts(const uint32_t *edges, uint8_t edgeCount) {
  // The loop task is modeled as blocked inside synchronous post("poll").
  // The registered hardware ISR callback is still invoked at each edge time.
  bool loopTaskBlocked = true;
  for (uint8_t i = 0; i < edgeCount; ++i) {
    assert(loopTaskBlocked);
    fireEdge(edges[i]);
  }
  loopTaskBlocked = false;
  assert(!loopTaskBlocked);
}

static void testTimestampedTwoBurstDrain() {
  CoinPulseCapture capture;
  resetCapture(capture);
  const uint32_t expected[] = {2000, 2050, 2600, 2650};
  for (uint32_t stamp : expected) fireEdge(stamp);

  CoinPulseEvent events[CoinPulseCapture::kMaxPulses] = {};
  uint8_t count = 0;
  bool overflow = false;
  capture.drain(events, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(!overflow);
  assert(count == 4);
  for (uint8_t i = 0; i < count; ++i) assert(events[i].atMs == expected[i]);
}

static void testFirstPulseDuringIdleSynchronousPollIsQueued() {
  CoinPulseCapture capture;
  resetCapture(capture);
  const uint32_t duringPoll[] = {2000};
  simulateSynchronousPollInterrupts(duringPoll, 1);

  CoinPulseEvent events[CoinPulseCapture::kMaxPulses] = {};
  uint8_t count = 0;
  bool overflow = false;
  capture.drain(events, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(!overflow);
  assert(count == 1);
  assert(events[0].atMs == 2000);
}

static void testTwoBurstsDuringIdleSynchronousPollKeepTimestamps() {
  CoinPulseCapture capture;
  resetCapture(capture);
  const uint32_t duringPoll[] = {2000, 2050, 2600, 2650};
  simulateSynchronousPollInterrupts(duringPoll, 4);

  CoinPulseEvent events[CoinPulseCapture::kMaxPulses] = {};
  uint8_t count = 0;
  bool overflow = false;
  capture.drain(events, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(!overflow);
  assert(count == 4);
  for (uint8_t i = 0; i < count; ++i) assert(events[i].atMs == duringPoll[i]);
}

static void testEdgeArrivingDuringDrainIsDeferred() {
  CoinPulseCapture capture;
  resetCapture(capture);
  fireEdge(1000);

  CoinPulseEvent first[CoinPulseCapture::kMaxPulses] = {};
  uint8_t firstCount = 0;
  bool firstOverflow = false;
  blaze_test_now_ms = 1050;
  blaze_test_interrupt_pending = true;
  capture.drain(first, CoinPulseCapture::kMaxPulses, &firstCount, &firstOverflow);

  assert(!firstOverflow);
  assert(firstCount == 1);
  assert(first[0].atMs == 1000);
  assert(!blaze_test_interrupt_pending);
#if defined(ESP8266)
  assert(blaze_test_interrupts_enabled);
#endif

  CoinPulseEvent second[CoinPulseCapture::kMaxPulses] = {};
  uint8_t secondCount = 0;
  bool secondOverflow = false;
  capture.drain(second, CoinPulseCapture::kMaxPulses, &secondCount, &secondOverflow);
  assert(!secondOverflow);
  assert(secondCount == 1);
  assert(second[0].atMs == 1050);
}

static void testWrapSafeDebounce() {
  CoinPulseCapture capture;
  resetCapture(capture);
  fireEdge(0xFFFFFFF0UL);
  fireEdge(0x0000001EUL);  // 46 ms after wrap: accepted.
  fireEdge(0x00000040UL);  // 34 ms after last accepted edge: debounced.
  fireEdge(0x00000060UL);  // 66 ms after last accepted edge: accepted.

  CoinPulseEvent events[CoinPulseCapture::kMaxPulses] = {};
  uint8_t count = 0;
  bool overflow = false;
  capture.drain(events, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(!overflow);
  assert(count == 3);
  assert(events[0].atMs == 0xFFFFFFF0UL);
  assert(events[1].atMs == 0x0000001EUL);
  assert(events[2].atMs == 0x00000060UL);
}

static void testQueueOverflowIsLatched() {
  CoinPulseCapture capture;
  resetCapture(capture);
  for (uint32_t i = 0; i < 21; ++i) fireEdge(1000U + i * 50U);

  CoinPulseEvent events[CoinPulseCapture::kMaxPulses] = {};
  uint8_t count = 0;
  bool overflow = false;
  capture.drain(events, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(overflow);
  assert(count == CoinPulseCapture::kMaxPulses);
  for (uint8_t i = 0; i < count; ++i) {
    assert(events[i].atMs == 1000U + static_cast<uint32_t>(i) * 50U);
  }

  count = 0;
  overflow = true;
  capture.drain(events, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(!overflow);
  assert(count == 0);
}

static void testOverflowLatchSurvivesRejectedDrain() {
  CoinPulseCapture capture;
  resetCapture(capture);
  for (uint32_t i = 0; i < 21; ++i) fireEdge(5000U + i * 50U);

  // The queue is full and its overflow latch is set. A caller with too little
  // output capacity must receive no partial data and must not clear either state.
  CoinPulseEvent undersized[CoinPulseCapture::kMaxPulses - 1] = {};
  uint8_t count = 99;
  bool overflow = false;
  capture.drain(undersized, CoinPulseCapture::kMaxPulses - 1, &count, &overflow);
  assert(overflow);
  assert(count == 0);

  CoinPulseEvent recovered[CoinPulseCapture::kMaxPulses] = {};
  count = 0;
  overflow = false;
  capture.drain(recovered, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(overflow);
  assert(count == CoinPulseCapture::kMaxPulses);
  for (uint8_t i = 0; i < count; ++i) {
    assert(recovered[i].atMs == 5000U + static_cast<uint32_t>(i) * 50U);
  }
}

static void testInsufficientDrainCapacityPreservesQueue() {
  CoinPulseCapture capture;
  resetCapture(capture);
  fireEdge(1000);
  fireEdge(1050);
  fireEdge(1100);

  CoinPulseEvent small[2] = {};
  uint8_t count = 0;
  bool overflow = false;
  capture.drain(small, 2, &count, &overflow);
  assert(overflow);
  assert(count == 0);

  CoinPulseEvent full[CoinPulseCapture::kMaxPulses] = {};
  count = 0;
  overflow = false;
  capture.drain(full, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(!overflow);
  assert(count == 3);
  assert(full[0].atMs == 1000);
  assert(full[1].atMs == 1050);
  assert(full[2].atMs == 1100);
}

static void testNullDrainOutputPreservesQueue() {
  CoinPulseCapture capture;
  resetCapture(capture);
  fireEdge(2000);
  fireEdge(2050);

  uint8_t count = 0;
  bool overflow = false;
  capture.drain(nullptr, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(overflow);
  assert(count == 0);

  CoinPulseEvent full[CoinPulseCapture::kMaxPulses] = {};
  count = 0;
  overflow = false;
  capture.drain(full, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(!overflow);
  assert(count == 2);
  assert(full[0].atMs == 2000);
  assert(full[1].atMs == 2050);
}

static void testNullDrainCountPointerPreservesQueue() {
  CoinPulseCapture capture;
  resetCapture(capture);
  fireEdge(3000);
  fireEdge(3050);

  CoinPulseEvent ignored[CoinPulseCapture::kMaxPulses] = {};
  bool untouchedOverflow = true;
  capture.drain(ignored, CoinPulseCapture::kMaxPulses, nullptr, &untouchedOverflow);
  assert(untouchedOverflow);

  CoinPulseEvent recovered[CoinPulseCapture::kMaxPulses] = {};
  uint8_t count = 0;
  bool overflow = false;
  capture.drain(recovered, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(!overflow);
  assert(count == 2);
  assert(recovered[0].atMs == 3000);
  assert(recovered[1].atMs == 3050);
}

static void testNullDrainOverflowPointerPreservesQueue() {
  CoinPulseCapture capture;
  resetCapture(capture);
  fireEdge(4000);
  fireEdge(4050);

  CoinPulseEvent ignored[CoinPulseCapture::kMaxPulses] = {};
  uint8_t untouchedCount = 99;
  capture.drain(ignored, CoinPulseCapture::kMaxPulses, &untouchedCount, nullptr);
  assert(untouchedCount == 99);

  CoinPulseEvent recovered[CoinPulseCapture::kMaxPulses] = {};
  uint8_t count = 0;
  bool overflow = false;
  capture.drain(recovered, CoinPulseCapture::kMaxPulses, &count, &overflow);
  assert(!overflow);
  assert(count == 2);
  assert(recovered[0].atMs == 4000);
  assert(recovered[1].atMs == 4050);
}



#include <string>

class FakeQuarantineFs;
class FakeQuarantineFile {
 public:
  FakeQuarantineFile(FakeQuarantineFs *fs, bool valid, bool appendMode)
      : fs_(fs), valid_(valid), appendMode_(appendMode), pos_(0) {}
  explicit operator bool() const { return valid_; }
  size_t size() const;
  int available() const;
  int read();
  size_t write(const uint8_t *data, size_t length);
  void flush() {}
  void close() {}
 private:
  FakeQuarantineFs *fs_;
  bool valid_;
  bool appendMode_;
  size_t pos_;
};

class FakeQuarantineFs {
 public:
  std::string data;
  bool existsFlag=false;
  bool failAppendOpen=false;
  bool shortWrite=false;
  bool corruptReadback=false;
  bool appendCompleted=false;
  int failReadAt=-1;

  bool exists(const char *path) const {
    return std::strcmp(path, "/coin-pulse-quarantine-v1.log")==0 && existsFlag;
  }
  FakeQuarantineFile open(const char *path, const char *mode) {
    if (std::strcmp(path, "/coin-pulse-quarantine-v1.log")!=0) return FakeQuarantineFile(this,false,false);
    if (mode[0]=='a') {
      if (failAppendOpen) return FakeQuarantineFile(this,false,true);
      return FakeQuarantineFile(this,true,true);
    }
    if (mode[0]=='r') {
      if (corruptReadback && appendCompleted && data.size()>1) {
        data[data.size()-2]=static_cast<char>(data[data.size()-2]^1);
        corruptReadback=false;
      }
      return FakeQuarantineFile(this,true,false);
    }
    return FakeQuarantineFile(this,false,false);
  }
};

size_t FakeQuarantineFile::size() const { return fs_->data.size(); }
int FakeQuarantineFile::available() const {
  return static_cast<int>(fs_->data.size()-pos_);
}
int FakeQuarantineFile::read() {
  if (fs_->failReadAt >= 0 && pos_ >= static_cast<size_t>(fs_->failReadAt)) return -1;
  if (pos_>=fs_->data.size()) return -1;
  return static_cast<unsigned char>(fs_->data[pos_++]);
}
size_t FakeQuarantineFile::write(const uint8_t *data, size_t length) {
  if (!valid_ || !appendMode_) return 0;
  size_t count=length;
  if (fs_->shortWrite && count>0) --count;
  fs_->data.append(reinterpret_cast<const char *>(data),count);
  fs_->existsFlag=true;
  fs_->appendCompleted=true;
  return count;
}

static void testSnapshotRetainsEdgesUntilAcknowledged() {
#if defined(ESP8266)
  const int pin=4;
#elif defined(ESP32)
  const int pin=27;
#endif
  CoinPulseCapture capture;
  assert(capture.begin(pin,1,onProbeEdge));
  capture.recordFromIsr(1000,kDebounceMs);
  capture.recordFromIsr(1050,kDebounceMs);
  CoinPulseEvent events[CoinPulseCapture::kMaxPulses]={};
  uint8_t count=0;
  bool overflow=false;
  uint32_t epoch=0;
  assert(capture.snapshot(events,CoinPulseCapture::kMaxPulses,&count,&overflow,&epoch));
  assert(count==2 && !overflow && epoch==0);
  assert(events[0].atMs==1000 && events[1].atMs==1050);

  capture.recordFromIsr(1100,kDebounceMs);
  assert(capture.acknowledge(count,epoch));
  count=0; overflow=true; epoch=0;
  assert(capture.snapshot(events,CoinPulseCapture::kMaxPulses,&count,&overflow,&epoch));
  assert(count==1 && !overflow && events[0].atMs==1100);
}

static void testOverflowEpochSurvivesOverflowDuringPersistence() {
#if defined(ESP8266)
  const int pin=4;
#elif defined(ESP32)
  const int pin=27;
#endif
  CoinPulseCapture capture;
  assert(capture.begin(pin,1,onProbeEdge));
  for (uint32_t i=0;i<21;++i) capture.recordFromIsr(1000U+i*50U,kDebounceMs);
  CoinPulseEvent events[CoinPulseCapture::kMaxPulses]={};
  uint8_t count=0;
  bool overflow=false;
  uint32_t epoch=0;
  assert(capture.snapshot(events,CoinPulseCapture::kMaxPulses,&count,&overflow,&epoch));
  assert(count==CoinPulseCapture::kMaxPulses && overflow && epoch==1);

  capture.recordFromIsr(3000,kDebounceMs); // A second edge is dropped while the first snapshot is being persisted.
  assert(capture.acknowledge(count,epoch));
  count=99; overflow=false; epoch=0;
  assert(capture.snapshot(events,CoinPulseCapture::kMaxPulses,&count,&overflow,&epoch));
  assert(count==0 && overflow && epoch==2);
  assert(capture.acknowledge(0,epoch));
  assert(capture.snapshot(events,CoinPulseCapture::kMaxPulses,&count,&overflow,&epoch));
  assert(count==0 && !overflow);
}

static void testQuarantineAppendReadbackAndOffsets() {
  FakeQuarantineFs fs;
  fs.data="seed\n"; fs.existsFlag=true;
  CoinPulseEvent events[2]={{101},{202}};
  assert(blaze_coin_quarantine::append(fs,events,2,false,0x123456789ABCDEF0ULL,"ADMISSION_DENIED"));
  assert(fs.data.compare(0,5,"seed\n")==0);
  assert(fs.data.find("PHXQ1|OFFSET=5|DEVICE=123456789ABCDEF0|COUNT=2|OVERFLOW=0|TIMES=101,202|REASON=ADMISSION_DENIED\n")!=std::string::npos);
  const size_t firstSize=fs.data.size();
  assert(blaze_coin_quarantine::append(fs,events,1,false,0x123456789ABCDEF0ULL,"PENDING_WRITE_FAILED"));
  assert(fs.data.find("PHXQ1|OFFSET="+std::to_string(firstSize)+"|")!=std::string::npos);
}

static void testOverflowOnlyQuarantineRecord() {
  FakeQuarantineFs fs;
  assert(blaze_coin_quarantine::append(fs,nullptr,0,true,0x1234ULL,"QUEUE_OVERFLOW"));
  assert(fs.data.find("COUNT=0|OVERFLOW=1|TIMES=|REASON=QUEUE_OVERFLOW\n")!=std::string::npos);
}

static void testQuarantineShortWriteLeavesUnappendableTail() {
  FakeQuarantineFs fs;
  fs.shortWrite=true;
  CoinPulseEvent event[1]={{500}};
  assert(!blaze_coin_quarantine::append(fs,event,1,false,0x1234ULL,"ADMISSION_DENIED"));
  fs.shortWrite=false;
  assert(!blaze_coin_quarantine::append(fs,event,1,false,0x1234ULL,"ADMISSION_DENIED"));
}

static void testQuarantineRejectsExistingTornTailWithoutAppending() {
  FakeQuarantineFs fs;
  fs.data="partial-record";
  fs.existsFlag=true;
  const std::string before=fs.data;
  CoinPulseEvent event[1]={{600}};
  assert(!blaze_coin_quarantine::append(fs,event,1,false,0x1234ULL,"ADMISSION_DENIED"));
  assert(fs.data==before);
}

static void testQuarantineRejectsPrefixReadFailureWithoutAppending() {
  FakeQuarantineFs fs;
  fs.data="seed\\n";
  fs.existsFlag=true;
  fs.failReadAt=2;
  const std::string before=fs.data;
  CoinPulseEvent event[1]={{700}};
  assert(!blaze_coin_quarantine::append(fs,event,1,false,0x1234ULL,"ADMISSION_DENIED"));
  assert(fs.data==before);
}

static void testQuarantineReadbackMismatchFailsClosed() {
  FakeQuarantineFs fs;
  fs.corruptReadback=true;
  CoinPulseEvent event[1]={{500}};
  assert(!blaze_coin_quarantine::append(fs,event,1,false,0x1234ULL,"ADMISSION_DENIED"));
}

static void testQuarantineOpenFailureAndCapacityFailClosed() {
  FakeQuarantineFs unavailable;
  unavailable.failAppendOpen=true;
  CoinPulseEvent event[1]={{500}};
  assert(!blaze_coin_quarantine::append(unavailable,event,1,false,0x1234ULL,"ADMISSION_DENIED"));

  FakeQuarantineFs full;
  full.data.assign(32768,'x');
  full.data.back()='\n';
  full.existsFlag=true;
  assert(!blaze_coin_quarantine::append(full,event,1,false,0x1234ULL,"ADMISSION_DENIED"));
}

static void testQuarantineRejectsUnsafeReason() {
  FakeQuarantineFs fs;
  CoinPulseEvent event[1]={{500}};
  assert(!blaze_coin_quarantine::append(fs,event,1,false,0x1234ULL,"BAD|REASON"));
}

int main() {
  testBeginRejectsInvalidPin();
  testSupportedCoinPinMapExact();
  testSnapshotRetainsEdgesUntilAcknowledged();
  testOverflowEpochSurvivesOverflowDuringPersistence();
  testQuarantineAppendReadbackAndOffsets();
  testOverflowOnlyQuarantineRecord();
  testQuarantineShortWriteLeavesUnappendableTail();
  testQuarantineRejectsExistingTornTailWithoutAppending();
  testQuarantineRejectsPrefixReadFailureWithoutAppending();
  testQuarantineReadbackMismatchFailsClosed();
  testQuarantineOpenFailureAndCapacityFailClosed();
  testQuarantineRejectsUnsafeReason();
  testBeginRejectsNullHandler();
  testBeginRejectsBoardInvalidPinsBeforeMapping();
  testInvalidReattachPreservesQueuedEdge();
  testValidReattachDoesNotDiscardQueuedEdge();
  testBeginRejectsUnmappedInterruptWithoutAttaching();
  testTimestampedTwoBurstDrain();
  testFirstPulseDuringIdleSynchronousPollIsQueued();
  testTwoBurstsDuringIdleSynchronousPollKeepTimestamps();
  testEdgeArrivingDuringDrainIsDeferred();
  testWrapSafeDebounce();
  testQueueOverflowIsLatched();
  testOverflowLatchSurvivesRejectedDrain();
  testInsufficientDrainCapacityPreservesQueue();
  testNullDrainOutputPreservesQueue();
  testNullDrainCountPointerPreservesQueue();
  testNullDrainOverflowPointerPreservesQueue();
#if defined(ESP8266)
  std::puts("COIN_PULSE_CAPTURE_HOST_PASS board=ESP8266 scenarios=20");
#elif defined(ESP32)
  std::puts("COIN_PULSE_CAPTURE_HOST_PASS board=ESP32 scenarios=18");
#else
  std::puts("COIN_PULSE_CAPTURE_HOST_PASS board=UNKNOWN scenarios=14");
#endif
  return 0;
}
