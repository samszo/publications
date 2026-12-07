-- Rend le bloc ::: {.auteurs} sous le titre de chapitre (PDF : page d'ouverture,
-- comme dans 01D.12 ; DOCX : style « Auteurs »).
-- Le bloc peut contenir, après la ligne des noms, une ligne par affiliation.
local function lignes(el)
  local out, cur = {}, {}
  local function flush() if #cur > 0 then table.insert(out, cur); cur = {} end end
  for _, b in ipairs(el.content) do
    if b.t == "Para" or b.t == "Plain" then
      for _, il in ipairs(b.content) do
        if il.t == "SoftBreak" or il.t == "LineBreak" then flush() else table.insert(cur, il) end
      end
      flush()
    end
  end
  local res = {}
  for _, l in ipairs(out) do if pandoc.utils.stringify(l):match("%S") then table.insert(res, l) end end
  return res
end
local function tex(inl)
  return (pandoc.write(pandoc.Pandoc({pandoc.Plain(inl)}), "latex"):gsub("%s+$", ""))
end
function Div(el)
  if el.classes:includes("auteurs") then
    local ls = lignes(el)
    if #ls == 0 then return {} end
    if FORMAT:match("latex") then
      local aff = {}
      for i = 2, #ls do table.insert(aff, tex(ls[i])) end
      return pandoc.RawBlock("latex", "\\chapterauteurs{" .. tex(ls[1]) .. "}{" .. table.concat(aff, "\\\\ ") .. "}")
    elseif FORMAT:match("html") then
      local blocks = {pandoc.Para(ls[1])}
      for i = 2, #ls do
        table.insert(blocks, pandoc.Div({pandoc.Para(ls[i])}, pandoc.Attr("", {"affiliation"})))
      end
      return pandoc.Div(blocks, pandoc.Attr("", {"auteurs"}))
    elseif FORMAT:match("docx") then
      local blocks = {pandoc.Div({pandoc.Para(ls[1])}, pandoc.Attr("", {}, {["custom-style"] = "Auteurs"}))}
      for i = 2, #ls do
        table.insert(blocks, pandoc.Div({pandoc.Para(ls[i])}, pandoc.Attr("", {}, {["custom-style"] = "Affiliations"})))
      end
      return blocks
    end
  end
  if el.classes:includes("motscles") and FORMAT:match("docx") then
    el.attributes["custom-style"] = "Mots-clés"; return el
  end
end
function Header(el)
  if el.classes:includes("hidden-heading") then return {} end
  -- page réservée à la version html (ex. index-termes.qmd) : titre retiré en pdf et docx
  if el.classes:includes("html-seulement") and not FORMAT:match("html") then return {} end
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
