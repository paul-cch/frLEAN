import FrLEAN.Citations

namespace FrLEAN.Transitional

def formerCommunityArticles : List Provision := [a77, a78, a79, a80, a81, a82, a83, a84, a85, a86, a87]

theorem former_community_title_renumbered_and_repealed :
    HasQuote title_XII 19581004 (law!"De la Communauté") ∧
    HasQuote title_XIII 19930728 (law!"De la Communauté") ∧ title_XIII.on 19950805 = some none :=
  ⟨Citations.communityTitleOriginal, Citations.communityTitleRenumbered, by decide +kernel⟩

theorem former_community_articles_repealed :
    formerCommunityArticles.all (fun article => article.check 19950805 none) = true := by decide +kernel

theorem article_one_loses_community :
    HasQuote a1 19581004 (law!"instituent une Communauté.") ∧
    a1.mentions 19950805 (law!"Communauté") = false ∧
    a1.mentions latestEdition (law!"Communauté") = false :=
  ⟨Citations.communityArticleOneOriginal, by decide +kernel, by decide +kernel⟩

theorem new_caledonia_reuses_article_numbers :
    a76.on 19980720 = some none ∧ a77.on 19980720 = some none ∧
    HasQuote a76 latestEdition (law!"avant le 31 décembre 1998") ∧
    HasQuote a77 latestEdition (law!"Après approbation de l'accord lors de la consultation prévue à l'article 76, la loi organique") :=
  ⟨by decide +kernel, by decide +kernel,
   Citations.newCaledoniaConsultationDeadline, Citations.newCaledoniaOrganicLaw⟩

end FrLEAN.Transitional
