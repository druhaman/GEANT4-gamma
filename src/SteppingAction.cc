#include "SteppingAction.hh"
#include "DetectorConstruction.hh"
#include "EventAction.hh"
#include "G4Step.hh"
#include "G4LogicalVolume.hh"
void SteppingAction::UserSteppingAction(const G4Step* step) {
  const auto energy = step->GetTotalEnergyDeposit();
  if (energy <= 0) return;
  const auto volume = step->GetPreStepPoint()->GetPhysicalVolume()->GetLogicalVolume();
  if (volume == fDetector->Crystal()) fEvent->AddCrystal(energy);
  else if (volume == fDetector->Plate()) fEvent->AddPlate(energy);
}
