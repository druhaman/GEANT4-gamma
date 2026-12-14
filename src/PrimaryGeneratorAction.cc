#include "PrimaryGeneratorAction.hh"
#include "G4ParticleGun.hh"
#include "G4Gamma.hh"
#include "G4SystemOfUnits.hh"
#include "G4PhysicalConstants.hh"
#include "Randomize.hh"
#include <cmath>
#include <algorithm>
PrimaryGeneratorAction::PrimaryGeneratorAction() : fGun(new G4ParticleGun(1)) {
  fGun->SetParticleDefinition(G4Gamma::GammaDefinition());
  fGun->SetParticleEnergy(661*keV);
  fGun->SetParticlePosition(G4ThreeVector(0,0,-5.5*mm));
}
PrimaryGeneratorAction::~PrimaryGeneratorAction() { delete fGun; }
void PrimaryGeneratorAction::GeneratePrimaries(G4Event* event) {
  // Uniform cos(theta) and phi gives isotropic directions over the full sphere.
  const auto z = 2*G4UniformRand()-1;
  const auto phi = twopi*G4UniformRand();
  const auto r = std::sqrt(std::max(0., 1-z*z));
  fGun->SetParticleMomentumDirection(G4ThreeVector(r*std::cos(phi),r*std::sin(phi),z));
  fGun->GeneratePrimaryVertex(event);
}
