"""C++ harness fixture for the output-enable sequencing lab.

Kept separate from Python orchestration so fixture changes remain easy to review.
"""

CPP = r'''
#include <iostream>
#include <vector>

static constexpr int HIGH=1, LOW=0, INPUT_PULLUP=2, OUTPUT=3;

// This fixture isolates output-latch sequencing; board pin policy is exercised
// separately by runtime_pin_config_lab.py.
bool runtimePinConfigValid=true;
bool validRuntimePins(int,int,int){ return true; }
struct SerialStub { void println(const char*) {} } Serial;
struct Event { int kind; int pin; int value; };
std::vector<Event> events;
void digitalWrite(int pin,int level){ events.push_back({1,pin,level}); }
void pinMode(int pin,int mode){ events.push_back({2,pin,mode}); }
static constexpr int FALLING=4, RISING=5;
int digitalPinToInterrupt(int pin){ return pin; }
void detachInterrupt(int) {}
void attachInterrupt(int,void (*)(void),int) {}
void coinEdgeISR() {}

int runCoinPin=4, runRelayPin=5, runLedPin=14;
bool runRelayActiveHigh=true, runLedActiveHigh=true, runCoinActiveLow=false;
@@DIGITAL_WRITE_MACRO@@
@@WRITE_LOGICAL@@
@@CONFIGURE_MACRO@@
@@CONFIGURE@@

int firstEvent(int kind,int pin,int value,int after=-1){
  for(size_t i=0;i<events.size();++i)
    if((int)i>after && events[i].kind==kind && events[i].pin==pin && events[i].value==value)
      return (int)i;
  return -1;
}

int scenario(bool activeHigh){
  events.clear();
  runCoinPin=4; runRelayPin=5; runLedPin=14;
  runRelayActiveHigh=activeHigh; runLedActiveHigh=activeHigh;
  configureRuntimePins(12,13,15);
  const int offLevel=activeHigh?LOW:HIGH;
  const int relayOff=firstEvent(1,13,offLevel);
  const int relayOutput=firstEvent(2,13,OUTPUT);
  const int ledOff=firstEvent(1,15,offLevel);
  const int ledOutput=firstEvent(2,15,OUTPUT);
  const int relayConfirm=firstEvent(1,13,offLevel,relayOutput);
  const int ledConfirm=firstEvent(1,15,offLevel,ledOutput);
  const int oldRelayOff=firstEvent(1,5,offLevel);
  const int oldLedOff=firstEvent(1,14,offLevel);
  if(relayOff<0 || relayOutput<0 || relayOff>=relayOutput){
    std::cerr<<"OUTPUT_SEQUENCE_FAIL relay OFF must precede OUTPUT mode\n"; return 10;
  }
  if(ledOff<0 || ledOutput<0 || ledOff>=ledOutput){
    std::cerr<<"OUTPUT_SEQUENCE_FAIL LED OFF must precede OUTPUT mode\n"; return 11;
  }
  if(relayConfirm<=relayOutput || ledConfirm<=ledOutput){
    std::cerr<<"OUTPUT_SEQUENCE_FAIL OFF level must be confirmed after OUTPUT mode\n"; return 12;
  }
  if(oldRelayOff<0 || oldLedOff<0 || oldRelayOff>=relayOutput || oldLedOff>=ledOutput){
    std::cerr<<"OUTPUT_SEQUENCE_FAIL old outputs were not disabled before reassignment\n"; return 13;
  }
  return 0;
}

int main(){
  int result=scenario(true); if(result) return result;
  result=scenario(false); if(result) return result;
  std::cout<<"OUTPUT_SEQUENCE_PASS active-high and active-low OFF preloaded before OUTPUT\n";
  return 0;
}
'''
