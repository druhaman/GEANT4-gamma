#pragma once
#include "G4UserSteppingAction.hh"
class DetectorConstruction;
class EventAction;
class SteppingAction final : public G4UserSteppingAction {
 public:
  SteppingAction(const DetectorConstruction* detector, EventAction* event)
    : fDetector(detector), fEvent(event) {}
  void UserSteppingAction(const G4Step*) override;
 private:
  const DetectorConstruction* fDetector;
  EventAction* fEvent;
};
