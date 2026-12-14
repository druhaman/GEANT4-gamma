#include "ActionInitialization.hh"
#include "DetectorConstruction.hh"
#include "G4EmLivermorePhysics.hh"
#include "G4EmParameters.hh"
#include "G4RunManager.hh"
#include "G4SystemOfUnits.hh"
#include "G4UImanager.hh"
#include "G4VModularPhysicsList.hh"
#include "G4Version.hh"
#ifdef GAMMA_UIVIS
#include "G4UIExecutive.hh"
#include "G4VisExecutive.hh"
#endif
#include <filesystem>
#include <fstream>
#include <memory>

class PhysicsList final : public G4VModularPhysicsList {
 public:
  PhysicsList() {
    SetVerboseLevel(0);
    defaultCutValue = 0.01 * mm;
    RegisterPhysics(new G4EmLivermorePhysics(0));
    auto p = G4EmParameters::Instance();
    p->SetFluo(true);
    p->SetAuger(true);
    p->SetDeexcitationIgnoreCut(true);
  }
  void SetCuts() override { SetCutsWithDefault(); }
};

int main(int argc, char** argv) {
  if (argc > 2) {
    G4cerr << "Usage: gamma_spectra [macro.mac]" << G4endl;
    return 2;
  }
  if (argc == 2 && !std::filesystem::is_regular_file(argv[1])) {
    G4cerr << "Macro file not found: " << argv[1] << G4endl;
    return 2;
  }
#ifndef GAMMA_UIVIS
  if (argc == 1) {
    G4cerr << "Visualization disabled. Use: bash run.sh test.mac" << G4endl;
    return 2;
  }
#endif
  std::filesystem::create_directories("out");
  std::ofstream("out/run_info.txt") << G4Version << "\n"
    << "Physics: G4EmLivermorePhysics; fluorescence + Auger\n"
    << "Production range cut: 0.01 mm; atomic deexcitation ignores cut\n"
    << "Source: point, isotropic 4pi; one monoenergetic gamma/event\n"
    << "Geometry: Al 30x30x1 mm; NaI diameter 40 mm, length 60 mm\n"
    << "Source to upstream Al face: 5 mm; downstream Al to NaI face: 5 mm\n"
    << "No optical photons, electronic noise or energy smearing\n";
  // Sequential manager: one CSV per run, no hidden dependency on thread files.
  auto run = std::make_unique<G4RunManager>();
  run->SetUserInitialization(new DetectorConstruction());
  run->SetUserInitialization(new PhysicsList());
  run->SetUserInitialization(new ActionInitialization());
  auto ui = G4UImanager::GetUIpointer();
  int status = 0;
#ifdef GAMMA_UIVIS
  auto vis = std::make_unique<G4VisExecutive>("Quiet");
  vis->Initialize();
  if (argc == 1) {
    auto session = std::make_unique<G4UIExecutive>(argc, argv);
    status = ui->ApplyCommand("/control/execute vis.mac");
    if (status == 0) session->SessionStart();
  } else
#endif
  {
    status = ui->ApplyCommand(G4String("/control/execute ") + argv[1]);
  }
  return status == 0 ? 0 : 1;
}
