import FrLEAN.Citations

namespace FrLEAN.Confidence

set_option maxHeartbeats 2000000

theorem limits_present_from_march_2009 :
    HasQuote a49 20090228 (law!"sur le vote d'un texte") ∧
    a49.mentions 20090228 (law!"un autre projet ou une proposition de loi par session") = false ∧
    HasQuote a49 20090301 (law!"sur le vote d'un projet de loi de finances ou de financement de la sécurité sociale") ∧
    HasQuote a49 20090301 (law!"pour un autre projet ou une proposition de loi par session") :=
  ⟨Citations.confidenceBeforeLimits, by decide +kernel,
   Citations.confidenceFinance, Citations.confidenceOther⟩

inductive BillKind where
  | finance
  | socialSecurityFinancing
  | other

/-- The session limit, given the number of earlier uses on other bills in that session. -/
def SessionLimitAllows (kind : BillKind) (otherUses : Nat) : Prop :=
  match kind with
  | .finance | .socialSecurityFinancing => True
  | .other => otherUses = 0

theorem first_other_bill_allowed : SessionLimitAllows .other 0 := rfl

theorem second_other_bill_fails (otherUses : Nat) :
    ¬ SessionLimitAllows .other (otherUses + 1) := by
  simp [SessionLimitAllows]

theorem financial_bills_unrestricted_by_other_bill_limit (otherUses : Nat) :
    SessionLimitAllows .finance otherUses ∧ SessionLimitAllows .socialSecurityFinancing otherUses :=
  ⟨trivial, trivial⟩

end FrLEAN.Confidence
