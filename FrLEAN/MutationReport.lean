import FrLEAN.Constitution
import FrLEAN.Kernel.Mutation

namespace FrLEAN

set_option maxHeartbeats 8000000

theorem historicalEditCount :
    (histories.map fun h => h.provision.edits.length).foldl (· + ·) 0 = 370 := by decide +kernel

theorem historicalMutationCount : mutationCount histories = 2005 := by decide +kernel

theorem noHistoricalSurvivors : survivors histories = [] := by decide +kernel

theorem historicalMutationsRejected :
    mutationCount histories - (survivors histories).length = 2005 := by
  rw [historicalMutationCount, noHistoricalSurvivors]
  rfl

theorem editionEditCount :
    (officialEdition.map fun block => block.adjustments.length).foldl (· + ·) 0 = 16 := by decide +kernel

theorem editionMutationTotal : editionMutationCount officialEdition = 72 := by decide +kernel

theorem noEditionSurvivors : editionSurvivors officialEdition = [] := by decide +kernel

end FrLEAN
