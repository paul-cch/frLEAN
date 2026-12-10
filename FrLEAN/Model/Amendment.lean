import FrLEAN.Citations

namespace FrLEAN.Amendment

inductive Initiative where
  | governmentProject
  | parliamentaryProposal
  deriving DecidableEq

inductive Decision where
  | referendum (approved : Bool)
  | congress (chosenByPresident : Bool) (ayes expressed : Nat)
  deriving DecidableEq

/-- Article 89's three fifths are measured against the votes expressed. -/
def CongressCarries (ayes expressed : Nat) : Prop :=
  0 < expressed ∧ ayes ≤ expressed ∧ 3 * expressed ≤ 5 * ayes

/-- Approval paths after deliberation. The two chambers must adopt identical text. -/
def Approves (initiative : Initiative) (identical : Bool) (decision : Decision) : Prop :=
  identical = true ∧
    match decision with
    | .referendum approved => approved = true
    | .congress chosen ayes expressed =>
      initiative = .governmentProject ∧ chosen = true ∧ CongressCarries ayes expressed

theorem referendum_for_either_initiative (initiative : Initiative) :
    Approves initiative true (.referendum true) := by
  simp [Approves]

theorem no_congress_for_parliamentary_proposal (chosen : Bool) (ayes expressed : Nat) :
    ¬ Approves .parliamentaryProposal true (.congress chosen ayes expressed) := by
  simp [Approves]

theorem identical_text_required (initiative : Initiative) (decision : Decision) :
    ¬ Approves initiative false decision := by
  simp [Approves]

theorem congress_threshold (ayes expressed : Nat) :
    Approves .governmentProject true (.congress true ayes expressed) ↔
      0 < expressed ∧ ayes ≤ expressed ∧ 3 * expressed ≤ 5 * ayes := by
  simp [Approves, CongressCarries]

theorem sixty_of_one_hundred_approves :
    Approves .governmentProject true (.congress true 60 100) := by
  rw [congress_threshold]
  omega

theorem fifty_nine_of_one_hundred_fails :
    ¬ Approves .governmentProject true (.congress true 59 100) := by
  rw [congress_threshold]
  omega

/-- The 1962 Article 11 referendum has its own official source and textual result. -/
theorem article11_route_1962 :
    HasQuote a11 19621108 (law!"peut soumettre au référendum tout projet de loi portant sur l'organisation des pouvoirs publics") ∧
    HasQuote a6 19621109 (law!"élu pour sept ans au suffrage universel direct") ∧
    References.decree1962.contains
      (law!"sera soumis au référendum le 28 octobre 1962 conformément aux dispositions de l'article 11 de la Constitution") = true :=
  ⟨Citations.article11Before1962, Citations.directElection,
   Text.contains_iff.mpr ⟨_, Citations.decreeInvokes11⟩⟩

end FrLEAN.Amendment
