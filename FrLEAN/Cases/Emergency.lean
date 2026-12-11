import FrLEAN.Citations

namespace FrLEAN.Emergency

set_option maxHeartbeats 1500000

theorem no_thirty_day_review_before_2008 :
    a16.mentions 20080724 (law!"Après trente jours") = false := by decide +kernel

theorem review_at_thirty_and_sixty_added_in_2008 :
    a16.mentions 20080724 (law!"au terme de soixante jours") = false ∧
    HasQuote a16 20080725 (law!"Après trente jours d'exercice des pouvoirs exceptionnels, le Conseil constitutionnel peut être saisi par le Président de l'Assemblée nationale, le Président du Sénat, soixante députés ou soixante sénateurs") ∧
    HasQuote a16 20080725 (law!"Il procède de plein droit à cet examen et se prononce dans les mêmes conditions au terme de soixante jours d'exercice des pouvoirs exceptionnels et à tout moment au-delà de cette durée.") :=
  ⟨by decide +kernel, Citations.emergencyReview30, Citations.emergencyReview60⟩

/-- The timed review paragraph, measured in elapsed days while powers are exercised. -/
def ReferralOpen (days : Nat) : Prop := 30 ≤ days
def ReviewAtSixty (days : Nat) : Prop := days = 60
def ReviewOnOwnInitiative (days : Nat) : Prop := 60 ≤ days

theorem referral_precedes_review_on_own_initiative :
    ReferralOpen 30 ∧ ¬ ReviewOnOwnInitiative 59 ∧ ReviewAtSixty 60 ∧
      ∀ days, ReviewOnOwnInitiative days → ReferralOpen days := by
  simp only [ReferralOpen, ReviewOnOwnInitiative, ReviewAtSixty]
  refine ⟨by omega, by omega, trivial, ?_⟩
  intro days review
  omega

theorem no_last_day_for_review (last : Nat) :
    ∃ later, last < later ∧ ReviewOnOwnInitiative later := by
  refine ⟨last + 60 + 1, by omega, ?_⟩
  unfold ReviewOnOwnInitiative
  omega

end FrLEAN.Emergency
