import Lean
import FrLEAN.Kernel.Text
/- Adapted from chiLEAN (LeanFrLEAN), Apache-2.0. See NOTICE. -/
/-! `law!"…"` elaborates UTF-8 text to two natural-number literals. -/
open Lean Elab Term Meta

namespace FrLEAN

partial def encodeBytes (b : ByteArray) (lo hi : Nat) : Nat :=
  if hi ≤ lo then 0
  else if hi = lo + 1 then (b.get! lo).toNat
  else
    let mid := (lo + hi) / 2
    encodeBytes b lo mid + (encodeBytes b mid hi) <<< (8 * (mid - lo))

/-- Divide-and-conquer inverse of `encodeBytes` for printing. -/
partial def decodeBytes (n c : Nat) (out : ByteArray) : ByteArray :=
  if n = 0 then out
  else if n = 1 then out.push (UInt8.ofNat c)
  else
    let h := n / 2
    decodeBytes (n - h) (c >>> (8 * h)) (decodeBytes h (c % (1 <<< (8 * h))) out)

/-- Decode a `Text` to its UTF-8 string (faster than `Text.toString`). -/
def Text.words (t : Text) : String :=
  (String.fromUTF8? (decodeBytes t.len t.code .empty)).getD "(not utf-8)"

def mkText (s : String) : Text :=
  let b := s.toUTF8
  ⟨b.size, encodeBytes b 0 b.size⟩

def textExpr (t : Text) : Expr :=
  mkApp2 (mkConst ``Text.mk) (mkNatLit t.len) (mkNatLit t.code)

elab:max "law!" s:str : term => return textExpr (mkText s.getString)

end FrLEAN
