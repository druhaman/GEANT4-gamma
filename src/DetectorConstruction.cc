#include "DetectorConstruction.hh"
#include "G4Box.hh"
#include "G4Tubs.hh"
#include "G4LogicalVolume.hh"
#include "G4NistManager.hh"
#include "G4PVPlacement.hh"
#include "G4SystemOfUnits.hh"
#include "G4PhysicalConstants.hh"
#include "G4VisAttributes.hh"
#include "G4Colour.hh"

G4VPhysicalVolume* DetectorConstruction::Construct() {
  auto nist = G4NistManager::Instance();
  auto world = new G4LogicalVolume(new G4Box("World", 20*cm, 20*cm, 20*cm),
                                 nist->FindOrBuildMaterial("G4_AIR"), "World");
  auto physical = new G4PVPlacement(nullptr, {}, world, "World", nullptr, false, 0, true);
  // Al centre z=0; source z=-5.5 mm; NaI front z=5.5 mm.
  fPlate = new G4LogicalVolume(new G4Box("Al", 15*mm, 15*mm, 0.5*mm),
                              nist->FindOrBuildMaterial("G4_Al"), "Al");
  new G4PVPlacement(nullptr, {}, fPlate, "Al", world, false, 0, true);
  fCrystal = new G4LogicalVolume(new G4Tubs("NaI", 0, 20*mm, 30*mm, 0, twopi),
                                nist->FindOrBuildMaterial("G4_SODIUM_IODIDE"), "NaI");
  new G4PVPlacement(nullptr, G4ThreeVector(0,0,35.5*mm), fCrystal, "NaI", world, false, 0, true);
  world->SetVisAttributes(G4VisAttributes::GetInvisible());
  fPlate->SetVisAttributes(G4VisAttributes(G4Colour(0.7,0.75,0.8,0.7)));
  fCrystal->SetVisAttributes(G4VisAttributes(G4Colour(0.15,0.65,0.25,0.65)));
  G4cout << "Geometry: Al 30x30x1 mm, NaI diameter 40 mm x 60 mm; gaps 5 mm on each side of Al." << G4endl;
  return physical;
}
