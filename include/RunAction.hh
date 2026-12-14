#pragma once
#include "G4UserRunAction.hh"
class RunAction final : public G4UserRunAction {
 public:
  RunAction();
  void BeginOfRunAction(const G4Run*) override;
  void EndOfRunAction(const G4Run*) override;
  void Record(double deposit, double incident);
 private:
  long fDetected = 0, fFull = 0;
};
