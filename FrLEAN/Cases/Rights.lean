import FrLEAN.Citations

namespace FrLEAN.Rights

set_option maxHeartbeats 2000000

theorem preamble_names_three_texts :
    HasQuote preamble latestEdition (law!"Déclaration de 1789") ∧
    HasQuote preamble latestEdition (law!"préambule de la Constitution de 1946") ∧
    HasQuote preamble 20050302 (law!"Charte de l'environnement de 2004") :=
  ⟨Citations.preambleDeclaration, Citations.preamble1946, Citations.preambleCharter⟩

theorem no_charter_reference_before_2005 :
    preamble.mentions 20050301 (law!"Charte de l'environnement") = false := by decide +kernel

theorem freedom_added_in_2024 :
    a34.mentions 20240309 (law!"interruption volontaire de grossesse") = false ∧
    HasQuote a34 latestEdition (law!"La loi détermine les conditions dans lesquelles s’exerce la liberté garantie à la femme d’avoir recours à une interruption volontaire de grossesse.") :=
  ⟨by decide +kernel, Citations.abortionFreedom⟩

end FrLEAN.Rights
