import FrLEAN
import Lean.Util.CollectAxioms

open Lean Elab Command

run_cmd do
  let env ← getEnv
  let permitted : List Name := [`propext, `Classical.choice, `Quot.sound]
  let mut theoremCount : Nat := 0
  for (name, info) in env.constants.toList do
    let some index := env.getModuleIdxFor? name | continue
    let moduleName := env.header.moduleNames[index]!
    unless (`FrLEAN).isPrefixOf moduleName do continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name} in {moduleName}"
    | .thmInfo _ => theoremCount := theoremCount + 1
    | _ => pure ()
    let used ← collectAxioms name
    let unexpected := used.filter (fun axiomName => !permitted.contains axiomName)
    unless unexpected.isEmpty do
      throwError "{name} uses nonstandard axioms {unexpected.toList}"
  if theoremCount = 0 then
    throwError "No frLEAN theorems audited"
  logInfo m!"Audited {theoremCount} frLEAN theorems. All dependencies use standard Lean axioms only."
