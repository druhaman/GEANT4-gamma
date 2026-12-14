#include "RunAction.hh"
#include "G4AnalysisManager.hh"
#include "G4Run.hh"
#include "G4SystemOfUnits.hh"
#include <cmath>
RunAction::RunAction() {
  auto analysis = G4AnalysisManager::Instance();
  analysis->SetDefaultFileType("csv");
  analysis->SetVerboseLevel(0);
  analysis->SetFileName("out/spectrum");
  analysis->CreateNtuple("events", "One isotropic gamma per event; energy in keV");
  for (auto name : {"Egamma_keV", "Edep_keV", "Eal_keV", "ux", "uy", "uz"})
    analysis->CreateNtupleDColumn(name);
  analysis->FinishNtuple();
}
void RunAction::BeginOfRunAction(const G4Run*) {
  fDetected = fFull = 0;
  G4AnalysisManager::Instance()->OpenFile();
}
void RunAction::Record(double e, double incident) {
  if (e > 0) ++fDetected;
  if (std::abs(e-incident) <= 1*keV) ++fFull;
}
void RunAction::EndOfRunAction(const G4Run* run) {
  auto analysis = G4AnalysisManager::Instance();
  analysis->Write(); analysis->CloseFile();
  G4cout << "Run completed: events=" << run->GetNumberOfEvent()
         << ", Edep>0=" << fDetected << ", |Edep-Egamma|<=1 keV=" << fFull << G4endl;
}
