import FrLEAN.Kernel.Corpus

/- Adapted from chiLEAN (LeanCarta), Apache-2.0. See NOTICE. -/

namespace FrLEAN

inductive Mutation where
  | drop | duplicate | delay | shift | oldByte | newByte
  deriving Repr, DecidableEq

def Mutation.kinds : List Mutation := [.drop, .duplicate, .delay, .shift, .oldByte, .newByte]

def corrupt (text : Text) : Option Text :=
  if text.len = 0 then none
  else
    let byte := text.code % 256
    some ⟨text.len, text.code - byte + (byte + 1) % 256⟩

def Mutation.apply (kind : Mutation) (edit : Edit) : Option (List Edit) :=
  match kind, edit.op with
  | .drop, _ => some []
  | .duplicate, _ => some [edit, edit]
  | .delay, _ => some [{edit with day := edit.day + 1}]
  | .shift, .splice pos old new => some [{edit with op := .splice (pos + 1) old new}]
  | .oldByte, .splice pos old new => (corrupt old).map fun bad => [{edit with op := .splice pos bad new}]
  | .oldByte, .omit old => (corrupt old).map fun bad => [{edit with op := .omit bad}]
  | .newByte, .splice pos old new => (corrupt new).map fun bad => [{edit with op := .splice pos old bad}]
  | .newByte, .create new => (corrupt new).map fun bad => [{edit with op := .create bad}]
  | _, _ => none

def History.mutants (h : History) : List (Nat × Mutation × History) :=
  h.provision.edits.zipIdx.flatMap fun (edit, index) =>
    Mutation.kinds.filterMap fun kind =>
      (kind.apply edit).map fun replacements =>
        let edits := h.provision.edits.take index ++ replacements ++ h.provision.edits.drop (index + 1)
        (index, kind, {h with provision := {h.provision with edits}})

def History.survivors (h : History) : List (Nat × Mutation) :=
  h.mutants.filterMap fun (index, kind, candidate) =>
    if candidate.ok then some (index, kind) else none

def mutationCount (histories : List History) : Nat :=
  (histories.map fun h => h.mutants.length).foldl (· + ·) 0

def survivors (histories : List History) : List (String × Nat × Mutation) :=
  histories.flatMap fun h => h.survivors.map fun (index, kind) => (h.provision.id, index, kind)

def EditionBlock.mutants (block : EditionBlock) : List (Nat × Mutation × EditionBlock) :=
  block.adjustments.zipIdx.flatMap fun (operation, index) =>
    (Mutation.kinds.filter (· != .delay)).filterMap fun kind =>
      (kind.apply ⟨0, [], operation⟩).map fun replacements =>
        let adjustments := block.adjustments.take index ++ replacements.map Edit.op ++
          block.adjustments.drop (index + 1)
        (index, kind, {block with adjustments})

def editionMutationCount (blocks : List EditionBlock) : Nat :=
  (blocks.map fun block => block.mutants.length).foldl (· + ·) 0

def editionSurvivors (blocks : List EditionBlock) : List (String × Nat × Mutation) :=
  blocks.flatMap fun block => block.mutants.filterMap fun (index, kind, candidate) =>
    if candidate.exact then some (block.provision.id, index, kind) else none

end FrLEAN
