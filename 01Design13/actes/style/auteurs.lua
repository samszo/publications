-- Rend le bloc ::: {.auteurs} sous le titre de chapitre (PDF : page d'ouverture,
-- comme dans 01D.12 ; DOCX : style « Auteurs »).
function Div(el)
  if el.classes:includes("auteurs") then
    if FORMAT:match("latex") then
      local txt = pandoc.utils.stringify(el)
      return pandoc.RawBlock("latex", "\\chapterauteurs{" .. txt .. "}")
    elseif FORMAT:match("docx") then
      el.attributes["custom-style"] = "Auteurs"; return el
    end
  end
  if el.classes:includes("motscles") and FORMAT:match("docx") then
    el.attributes["custom-style"] = "Mots-clés"; return el
  end
end
function Header(el)
  if el.classes:includes("hidden-heading") then return {} end
end
-- Emplacements à compléter : surlignés pour qu'ils sautent aux yeux à la relecture.
function Span(el)
  if el.classes:includes("a-completer") then
    if FORMAT:match("latex") then
      return {pandoc.RawInline("latex", "\\colorbox{yellow}{"), el, pandoc.RawInline("latex", "}")}
    elseif FORMAT:match("docx") then
      el.attributes["custom-style"] = "À compléter"; return el
    end
  end
end
