import FrLEAN.Kernel.Text

/- Adapted from chiLEAN (LeanCarta), Apache-2.0. See NOTICE. -/

namespace FrLEAN

abbrev Day := Nat

def promulgation : Day := 19581004

inductive Op where
  | create (new : Text)
  | splice (pos : Nat) (old new : Text)
  | omit (old : Text)
  deriving Repr

structure Edit where
  day : Day
  sources : List String
  op : Op
  deriving Repr

def sameText : Option Text → Option Text → Bool
  | none, none => true
  | some a, some b => Nat.beq a.len b.len && Nat.beq a.code b.code
  | _, _ => false

theorem sameText_eq {a b : Option Text} (h : sameText a b = true) : a = b := by
  cases a <;> cases b <;> simp_all [sameText]
  rename_i a b
  cases a
  cases b
  simp_all

/-- Outer `none` indicates an edit that fails its precondition. -/
def Op.run : Op → Option Text → Option (Option Text)
  | .create new, none =>
    bif Nat.blt new.code (256 ^ new.len) then some (some new) else none
  | .splice i old new, some t =>
    bif t.has i old && Nat.blt new.code (256 ^ new.len)
    then some (some (t.splice i old.len new)) else none
  | .omit old, some t =>
    bif sameText (some old) (some t) then some none else none
  | _, _ => none

theorem Op.run_splice {i : Nat} {old new t u : Text}
    (h : (Op.splice i old new).run (some t) = some (some u)) :
    (t.bytes.drop i).take old.len = old.bytes ∧
    u.bytes = t.bytes.take i ++ new.bytes ++ t.bytes.drop (i + old.len) := by
  cases hb : (t.has i old && Nat.blt new.code (256 ^ new.len)) with
  | false => simp [Op.run, hb] at h
  | true =>
    simp only [Op.run, hb, Bool.cond_true, Option.some.injEq] at h
    rw [Bool.and_eq_true] at hb
    subst h
    refine ⟨Text.has_sound hb.1, Text.splice_bytes ?_ (Nat.le_of_ble_eq_true hb.2)⟩
    have h1 := hb.1
    simp only [Text.has, Bool.and_eq_true] at h1
    exact Nat.le_of_ble_eq_true h1.1

def replay : List Edit → Day → Option Text → Option (Option Text)
  | [], _, t => some t
  | e :: es, day, t =>
    bif Nat.ble day e.day then
      match e.op.run t with
      | some u => replay es e.day u
      | none => none
    else none

structure Provision where
  id : String
  original : Option Text
  edits : List Edit
  today : Option Text

def Provision.on (p : Provision) (day : Day) : Option (Option Text) :=
  if day < promulgation then some none
  else replay (p.edits.filter (fun edit => Nat.ble edit.day day)) promulgation p.original

def Provision.check (p : Provision) (day : Day) (expected : Option Text) : Bool :=
  match p.on day with
  | some result => sameText result expected
  | none => false

theorem Provision.check_sound {p : Provision} {day : Day} {expected : Option Text}
    (h : p.check day expected = true) : p.on day = some expected := by
  unfold check at h
  split at h
  · rename_i result equality
    rw [equality, sameText_eq h]
  · cases h

def Provision.currentExact (p : Provision) : Bool :=
  match replay p.edits promulgation p.original with
  | some result => sameText result p.today
  | none => false

theorem Provision.currentExact_sound {p : Provision} (h : p.currentExact = true) :
    replay p.edits promulgation p.original = some p.today := by
  unfold currentExact at h
  split at h
  · rename_i result equality
    rw [equality, sameText_eq h]
  · cases h

/-- Check each checkpoint in one pass. Every edit must belong to a checkpoint. -/
def checkHistory : List (Day × Option Text) → List Edit → Day → Option Text → Bool
  | [], edits, _, _ => edits.isEmpty
  | (day, expected) :: checkpoints, edits, previous, current =>
    let batch := edits.takeWhile (fun edit => edit.day == day)
    Nat.blt previous day &&
      match replay batch day current with
      | some result =>
        sameText result expected &&
          checkHistory checkpoints (edits.drop batch.length) day result
      | none => false

def Provision.historyExact (p : Provision) (checkpoints : List (Day × Option Text)) : Bool :=
  checkHistory checkpoints p.edits promulgation p.original

end FrLEAN
