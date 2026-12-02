#include <CoinPulseQuarantine.h>

#include <cassert>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <string>

static const char *kPath = "/coin-pulse-quarantine-v1.log";

class FakeFs;
class FakeFile {
 public:
  FakeFile() : fs_(nullptr), valid_(false), append_(false), cursor_(0) {}
  FakeFile(FakeFs *fs, bool valid, bool append)
      : fs_(fs), valid_(valid), append_(append), cursor_(0) {}
  explicit operator bool() const { return valid_; }
  size_t size() const;
  int read();
  int available() const;
  size_t write(const uint8_t *bytes, size_t length);
  void flush();
  void close();

 private:
  FakeFs *fs_;
  bool valid_;
  bool append_;
  size_t cursor_;
};

class FakeFs {
 public:
  std::string data;
  bool fileExists = false;
  bool failAppendOpen = false;
  bool failNextReadOpen = false;
  bool shortWriteNext = false;
  bool corruptWriteNext = false;
  bool extraByteNext = false;
  bool mutatePrefixOnWrite = false;
  bool corruptReadbackNext = false;
  bool failReadbackNext = false;
  int failReadAt = -1;
  int corruptReadAt = -1;
  bool appendStarted = false;
  bool lastAppendFlushed = false;
  bool lastAppendClosed = false;
  bool readbackOpenedAfterFlushAndClose = false;

  bool exists(const char *path) const {
    return std::strcmp(path, kPath) == 0 && fileExists;
  }

  FakeFile open(const char *path, const char *mode) {
    if (std::strcmp(path, kPath) != 0) return FakeFile();
    if (mode[0] == 'r') {
      if (appendStarted) {
        readbackOpenedAfterFlushAndClose = lastAppendFlushed && lastAppendClosed;
      }
      if (failNextReadOpen) {
        failNextReadOpen = false;
        return FakeFile();
      }
      return FakeFile(this, fileExists, false);
    }
    if (mode[0] == 'a') {
      appendStarted = true;
      lastAppendFlushed = false;
      lastAppendClosed = false;
      readbackOpenedAfterFlushAndClose = false;
      if (failAppendOpen) {
        failAppendOpen = false;
        return FakeFile();
      }
      fileExists = true;
      return FakeFile(this, true, true);
    }
    return FakeFile();
  }
};

size_t FakeFile::size() const {
  return valid_ ? fs_->data.size() : 0;
}

void FakeFile::flush() {
  if (valid_ && append_) fs_->lastAppendFlushed = true;
}

void FakeFile::close() {
  if (valid_ && append_) fs_->lastAppendClosed = true;
  valid_ = false;
}

int FakeFile::read() {
  if (!valid_ || append_ || cursor_ >= fs_->data.size()) return -1;
  const size_t at = cursor_++;
  if (fs_->failReadAt >= 0 && at == static_cast<size_t>(fs_->failReadAt)) return -1;
  int value = static_cast<unsigned char>(fs_->data[at]);
  if (fs_->corruptReadAt >= 0 && at == static_cast<size_t>(fs_->corruptReadAt)) value ^= 0x01;
  return value;
}

int FakeFile::available() const {
  if (!valid_ || append_ || cursor_ >= fs_->data.size()) return 0;
  return static_cast<int>(fs_->data.size() - cursor_);
}

size_t FakeFile::write(const uint8_t *bytes, size_t length) {
  if (!valid_ || !append_ || bytes == nullptr) return 0;
  if (fs_->mutatePrefixOnWrite && !fs_->data.empty()) {
    fs_->data[0] = static_cast<char>(fs_->data[0] ^ 0x01);
    fs_->mutatePrefixOnWrite = false;
  }
  size_t written = length;
  if (fs_->shortWriteNext) {
    written = length == 0 ? 0 : length - 1;
    fs_->shortWriteNext = false;
  }
  fs_->data.append(reinterpret_cast<const char *>(bytes), written);
  if (fs_->corruptWriteNext && written > 0) {
    fs_->data.back() = static_cast<char>(fs_->data.back() ^ 0x01);
    fs_->corruptWriteNext = false;
  }
  if (fs_->extraByteNext) {
    fs_->data.push_back('X');
    fs_->extraByteNext = false;
  }
  if (fs_->corruptReadbackNext) {
    fs_->corruptReadAt = static_cast<int>(fs_->data.size() - written);
    fs_->corruptReadbackNext = false;
  }
  if (fs_->failReadbackNext) {
    fs_->failReadAt = static_cast<int>(fs_->data.size() - written);
    fs_->failReadbackNext = false;
  }
  return written;
}

static bool append(FakeFs &fs, const CoinPulseEvent *events, uint8_t count,
                   bool overflow, const char *reason) {
  return blaze_coin_quarantine::append(fs, events, count, overflow,
                                       0x1234ULL, reason);
}

static void testValidAppendAndOffset() {
  FakeFs fs;
  const CoinPulseEvent events[] = {{1000}, {1040}};
  assert(append(fs, events, 2, false, "ADMISSION_DENIED"));
  const std::string expected =
      "PHXQ1|OFFSET=0|DEVICE=0000000000001234|COUNT=2|OVERFLOW=0|TIMES=1000,1040|REASON=ADMISSION_DENIED\n";
  assert(fs.data == expected);
  const size_t firstLength = fs.data.size();
  assert(append(fs, events, 1, false, "TARGET_CHANGED"));
  const std::string secondPrefix = "PHXQ1|OFFSET=" + std::to_string(firstLength) + "|";
  assert(fs.data.compare(firstLength, secondPrefix.size(), secondPrefix) == 0);
  assert(fs.data.back() == '\n');
}

static void testFlushAndClosePrecedeReadback() {
  FakeFs fs;
  const CoinPulseEvent event[] = {{1000}};
  assert(append(fs, event, 1, false, "ADMISSION_DENIED"));
  assert(fs.lastAppendFlushed);
  assert(fs.lastAppendClosed);
  assert(fs.readbackOpenedAfterFlushAndClose);
}

static void testZeroCountOverflowRecord() {
  FakeFs fs;
  assert(append(fs, nullptr, 0, true, "QUEUE_OVERFLOW"));
  assert(fs.data.find("|COUNT=0|OVERFLOW=1|TIMES=|REASON=QUEUE_OVERFLOW\n") != std::string::npos);
}

static void testInvalidInputsAreRejected() {
  FakeFs fs;
  const CoinPulseEvent event[] = {{1000}};
  assert(!append(fs, nullptr, 1, false, "ADMISSION_DENIED"));
  assert(!append(fs, event, 0, false, "ADMISSION_DENIED"));
  assert(!append(fs, event, 21, false, "ADMISSION_DENIED"));
  assert(!append(fs, event, 1, false, "admission_denied"));
  assert(!append(fs, event, 1, false, "BAD-REASON"));
  assert(fs.data.empty());
}

static void testAppendOpenFailure() {
  FakeFs fs;
  const CoinPulseEvent event[] = {{1000}};
  fs.failAppendOpen = true;
  assert(!append(fs, event, 1, false, "ADMISSION_DENIED"));
  assert(fs.data.empty());
  assert(!fs.fileExists);
}

static void testShortWriteLeavesTornTailAndBlocksNextAppend() {
  FakeFs fs;
  const CoinPulseEvent event[] = {{1000}};
  fs.shortWriteNext = true;
  assert(!append(fs, event, 1, false, "ADMISSION_DENIED"));
  assert(!fs.data.empty());
  assert(fs.data.back() != '\n');
  const std::string torn = fs.data;
  assert(!append(fs, event, 1, false, "ADMISSION_DENIED"));
  assert(fs.data == torn);
}

static void testReadbackWriteCorruptionRejected() {
  FakeFs fs;
  const CoinPulseEvent event[] = {{1000}};
  fs.corruptWriteNext = true;
  assert(!append(fs, event, 1, false, "ADMISSION_DENIED"));
}

static void testReadbackCorruptionRejected() {
  FakeFs fs;
  const CoinPulseEvent event[] = {{1000}};
  fs.corruptReadbackNext = true;
  assert(!append(fs, event, 1, false, "ADMISSION_DENIED"));
}

static void testReadbackShortReadRejected() {
  FakeFs fs;
  const CoinPulseEvent event[] = {{1000}};
  fs.failReadbackNext = true;
  assert(!append(fs, event, 1, false, "ADMISSION_DENIED"));
}

static void testExistingPrefixMutationRejected() {
  FakeFs fs;
  const CoinPulseEvent event[] = {{1000}};
  assert(append(fs, event, 1, false, "ADMISSION_DENIED"));
  fs.mutatePrefixOnWrite = true;
  assert(!append(fs, event, 1, false, "TARGET_CHANGED"));
}

static void testExtraWriteRejected() {
  FakeFs fs;
  const CoinPulseEvent event[] = {{1000}};
  fs.extraByteNext = true;
  assert(!append(fs, event, 1, false, "ADMISSION_DENIED"));
}

static void testReadbackOpenFailureRejected() {
  FakeFs fs;
  const CoinPulseEvent event[] = {{1000}};
  fs.failNextReadOpen = true;
  assert(!append(fs, event, 1, false, "ADMISSION_DENIED"));
}

static void testTornExistingTailRejected() {
  FakeFs fs;
  fs.fileExists = true;
  fs.data = "PHXQ1|PARTIAL";
  const CoinPulseEvent event[] = {{1000}};
  assert(!append(fs, event, 1, false, "ADMISSION_DENIED"));
  assert(fs.data == "PHXQ1|PARTIAL");
}

static void testLogCapacityRejectedWithoutMutation() {
  FakeFs fs;
  fs.fileExists = true;
  fs.data.assign(blaze_coin_quarantine::kMaxLogBytes, 'X');
  fs.data.back() = '\n';
  const std::string before = fs.data;
  const CoinPulseEvent event[] = {{1000}};
  assert(!append(fs, event, 1, false, "ADMISSION_DENIED"));
  assert(fs.data == before);
}

static void testUnreadableExistingPrefixRejected() {
  FakeFs fs;
  fs.fileExists = true;
  fs.data = "PHXQ1|GOOD\n";
  fs.failReadAt = 2;
  const std::string before = fs.data;
  const CoinPulseEvent event[] = {{1000}};
  assert(!append(fs, event, 1, false, "ADMISSION_DENIED"));
  assert(fs.data == before);
}

int main() {
#if defined(ESP8266)
  const char *board = "ESP8266";
#elif defined(ESP32)
  const char *board = "ESP32";
#else
#error "Host quarantine contract requires an ESP8266 or ESP32 board selection"
#endif
  testValidAppendAndOffset();
  testFlushAndClosePrecedeReadback();
  testZeroCountOverflowRecord();
  testInvalidInputsAreRejected();
  testAppendOpenFailure();
  testShortWriteLeavesTornTailAndBlocksNextAppend();
  testReadbackWriteCorruptionRejected();
  testReadbackCorruptionRejected();
  testReadbackShortReadRejected();
  testExistingPrefixMutationRejected();
  testExtraWriteRejected();
  testReadbackOpenFailureRejected();
  testTornExistingTailRejected();
  testLogCapacityRejectedWithoutMutation();
  testUnreadableExistingPrefixRejected();
  std::cout << "COIN_PULSE_QUARANTINE_HOST_PASS board=" << board << " scenarios=15\n";
  return 0;
}
