import FrLEAN.Kernel.History

namespace FrLEAN

structure History where
  provision : Provision
  checkpoints : List (Day × Option Text)

def History.ok (h : History) : Bool :=
  h.provision.historyExact h.checkpoints && h.provision.currentExact

structure EditionBlock where
  provision : Provision
  label : Option Text
  adjustments : List Op
  official : Text

def EditionBlock.rebuilt (block : EditionBlock) : Option Text := do
  let current ← replay block.provision.edits promulgation block.provision.original
  let adjusted ← block.adjustments.foldlM (fun text edit => edit.run text) current
  adjusted

def EditionBlock.exact (block : EditionBlock) : Bool :=
  sameText block.rebuilt (some block.official)

def assemble (text : EditionBlock → Option Text) (blocks : List EditionBlock) : List Text :=
  blocks.flatMap fun block => block.label.toList ++ (text block).toList

def documentBytes (blocks : List Text) : List Nat :=
  List.intercalate [10, 10] (blocks.map Text.bytes) ++ [10]

theorem assemble_exact (blocks : List EditionBlock) (h : blocks.all EditionBlock.exact = true) :
    assemble EditionBlock.rebuilt blocks = assemble (some ∘ EditionBlock.official) blocks := by
  induction blocks with
  | nil => rfl
  | cons block rest ih =>
    simp only [List.all_cons, Bool.and_eq_true] at h
    have exactBody : block.rebuilt = some block.official := sameText_eq h.1
    simp only [assemble, List.flatMap_cons] at ih ⊢
    rw [ih h.2, exactBody]
    rfl

structure VersionOrder where
  day : Day
  ids : List String

def sameIds : List String → List String → Bool
  | [], remaining => remaining.isEmpty
  | id :: ids, remaining => remaining.contains id && sameIds ids (remaining.erase id)

def VersionOrder.exact (provisions : List Provision) (order : VersionOrder) : Bool :=
  let present := provisions.filterMap fun p => (p.on order.day).join.map fun _ => p.id
  sameIds order.ids present

end FrLEAN
