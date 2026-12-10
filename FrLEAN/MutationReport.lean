import FrLEAN.Constitution
import FrLEAN.Kernel.Mutation

namespace FrLEAN

set_option maxHeartbeats 8000000

theorem historicalEditCount :
    (histories.map fun h => h.provision.edits.length).foldl (· + ·) 0 = 392 := by decide +kernel

theorem historicalMutationCount : mutationCount histories = 2129 := by decide +kernel

theorem noHistoricalSurvivors : survivors histories = [] := by decide +kernel

theorem historicalMutationsRejected :
    mutationCount histories - (survivors histories).length = 2129 := by
  rw [historicalMutationCount, noHistoricalSurvivors]
  rfl

theorem editionEditCount :
    (officialEdition.map fun block => block.adjustments.length).foldl (· + ·) 0 = 27 := by decide +kernel

theorem editionMutationTotal : editionMutationCount officialEdition = 124 := by decide +kernel

theorem noEditionSurvivors : editionSurvivors officialEdition = [] := by decide +kernel

end FrLEAN
