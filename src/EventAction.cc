#include "EventAction.hh"
#include "RunAction.hh"
#include "G4AnalysisManager.hh"
#include "G4Event.hh"
#include "G4PrimaryVertex.hh"
#include "G4PrimaryParticle.hh"
#include "G4SystemOfUnits.hh"
void EventAction::BeginOfEventAction(const G4Event*) { fCrystal = fPlate = 0; }
void EventAction::EndOfEventAction(const G4Event* event) {
  auto primary = event->GetPrimaryVertex()->GetPrimary();
  const auto energy = primary->GetKineticEnergy();
  const auto direction = primary->GetMomentumDirection();
  auto analysis = G4AnalysisManager::Instance();
  analysis->FillNtupleDColumn(0, energy/keV);
  analysis->FillNtupleDColumn(1, fCrystal/keV);
  analysis->FillNtupleDColumn(2, fPlate/keV);
  analysis->FillNtupleDColumn(3, direction.x());
  analysis->FillNtupleDColumn(4, direction.y());
  analysis->FillNtupleDColumn(5, direction.z());
  analysis->AddNtupleRow();
  fRun->Record(fCrystal, energy);
}
