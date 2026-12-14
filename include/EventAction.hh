#pragma once
#include "G4UserEventAction.hh"
class RunAction;
class EventAction final : public G4UserEventAction {
 public:
  explicit EventAction(RunAction* run) : fRun(run) {}
  void BeginOfEventAction(const G4Event*) override;
  void EndOfEventAction(const G4Event*) override;
  void AddCrystal(double e) { fCrystal += e; }
  void AddPlate(double e) { fPlate += e; }
 private:
  RunAction* fRun;
  double fCrystal = 0, fPlate = 0;
};
