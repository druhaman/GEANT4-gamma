#include "ActionInitialization.hh"
#include "DetectorConstruction.hh"
#include "PrimaryGeneratorAction.hh"
#include "RunAction.hh"
#include "EventAction.hh"
#include "SteppingAction.hh"
#include "G4RunManager.hh"
void ActionInitialization::Build() const {
  const auto detector = static_cast<const DetectorConstruction*>(
    G4RunManager::GetRunManager()->GetUserDetectorConstruction());
  auto run = new RunAction();
  auto event = new EventAction(run);
  SetUserAction(new PrimaryGeneratorAction());
  SetUserAction(run);
  SetUserAction(event);
  SetUserAction(new SteppingAction(detector,event));
}
