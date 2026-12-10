import FrLEAN.Kernel.History
import FrLEAN.Kernel.Syntax

/- Adapted from chiLEAN (LeanCarta), Apache-2.0. See NOTICE. -/

namespace FrLEAN

def HasQuote (p : Provision) (day : Day) (quote : Text) : Prop :=
  ∃ text offset, p.on day = some (some text) ∧ text.has offset quote = true

def quoteAt (p : Provision) (day : Day) (offset : Nat) (quote : Text) : Bool :=
  match p.on day with
  | some (some text) => text.has offset quote
  | _ => false

theorem quote_of_at {p : Provision} {day offset : Nat} {quote : Text}
    (h : quoteAt p day offset quote = true) : HasQuote p day quote := by
  unfold quoteAt at h
  split at h
  · rename_i text equality
    exact ⟨text, offset, equality, h⟩
  · cases h

theorem HasQuote.bytes {p : Provision} {day : Day} {quote : Text}
    (h : HasQuote p day quote) :
    ∃ text offset, p.on day = some (some text) ∧
      (text.bytes.drop offset).take quote.len = quote.bytes := by
  obtain ⟨text, offset, equality, contained⟩ := h
  exact ⟨text, offset, equality, Text.has_sound contained⟩

namespace Text

def contains (text quote : Text) : Bool :=
  (List.range (text.len - quote.len + 1)).any fun offset => text.has offset quote

theorem contains_iff {text quote : Text} :
    text.contains quote = true ↔ ∃ offset, text.has offset quote = true := by
  simp only [contains, List.any_eq_true, List.mem_range]
  constructor
  · rintro ⟨offset, _, found⟩
    exact ⟨offset, found⟩
  · rintro ⟨offset, found⟩
    have parts := found
    simp only [has, Bool.and_eq_true] at parts
    have fits := Nat.le_of_ble_eq_true parts.1
    exact ⟨offset, by omega, found⟩

end Text

def Provision.mentions (p : Provision) (day : Day) (quote : Text) : Bool :=
  match p.on day with
  | some (some text) => text.contains quote
  | _ => false

end FrLEAN
