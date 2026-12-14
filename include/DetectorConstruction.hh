#pragma once
#include "G4VUserDetectorConstruction.hh"
class G4LogicalVolume;
class DetectorConstruction final : public G4VUserDetectorConstruction {
 public:
  G4VPhysicalVolume* Construct() override;
  const G4LogicalVolume* Crystal() const { return fCrystal; }
  const G4LogicalVolume* Plate() const { return fPlate; }
 private:
  G4LogicalVolume* fCrystal = nullptr;
  G4LogicalVolume* fPlate = nullptr;
};
