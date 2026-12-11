import FrLEAN.Constitution
import FrLEAN.Kernel.Syntax
import Lean.Data.Json

open FrLEAN Lean

def replaySnapshot (version : VersionOrder) : IO Json := do
  let bodies ← provisions.mapM fun provision => do
    let some text := provision.on version.day
      | throw (IO.userError s!"Invalid replay of {provision.id} on {version.day}")
    return (provision.id, toJson (text.map Text.words))
  pure <| Json.mkObj [
    ("day", toJson version.day),
    ("order", toJson version.ids),
    ("bodies", Json.mkObj bodies)]

def main : IO Unit := do
  let versions ← versionOrders.mapM replaySnapshot
  let bytes := ByteArray.mk (replayedCurrentBytes.map UInt8.ofNat).toArray
  let some document := String.fromUTF8? bytes
    | throw (IO.userError "The current replay is not UTF-8")
  IO.println <| (Json.mkObj [("versions", toJson versions), ("current", toJson document)]).compress
