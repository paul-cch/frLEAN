import FrLEAN.Citations

namespace FrLEAN.Presidency

theorem term_changes :
    HasQuote a6 19621109 (law!"élu pour sept ans au suffrage universel direct") ∧
    HasQuote a6 20001003 (law!"élu pour cinq ans au suffrage universel direct") ∧
    HasQuote a6 20080725 (law!"Nul ne peut exercer plus de deux mandats consécutifs.") :=
  ⟨Citations.directElection, Citations.presidentialFiveYearTerm,
    Citations.presidentialConsecutiveLimit⟩

theorem vacancy_restrictions :
    HasQuote a7 latestEdition
      (law!"Il ne peut être fait application ni des articles 49 et 50 ni de l'article 89 de la Constitution durant la vacance de la Présidence de la République") ∧
    HasQuote a7 latestEdition
      (law!"à l'exception de celles prévues aux articles 11 et 12 ci-dessous") :=
  ⟨Citations.presidentialVacancyProcedures, Citations.presidentialInterimExceptions⟩

end FrLEAN.Presidency
