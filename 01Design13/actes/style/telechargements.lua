-- Version html : sous les auteurs de chaque chapitre, liens pour télécharger
-- le chapitre en PDF et en DOCX. Les fichiers viennent de _chapitres/
-- (produits par outils/chapitres.py) et sont copiés dans _book/telechargements/
-- par outils/telechargements.py après le rendu.
if not FORMAT:match("html") then return {} end

local function chapitre()
  local f = quarto and quarto.doc and quarto.doc.input_file or ""
  return f:match("[/\\]chapitres[/\\]([^/\\]+)%.qmd$")
end

local function racine()
  local d = quarto and quarto.project and quarto.project.directory
  if d and d ~= "" then return d .. "/" end
  return ""
end

local function existe(p)
  local h = io.open(p, "rb")
  if h then h:close(); return true end
  return false
end

function Pandoc(doc)
  local nom = chapitre()
  if not nom then return nil end
  local liens = {}
  for _, f in ipairs({{"pdf", "PDF"}, {"docx", "DOCX"}}) do
    if existe(racine() .. "_chapitres/" .. nom .. "." .. f[1]) then
      table.insert(liens, pandoc.Link({pandoc.Str(f[2])},
        "../telechargements/" .. nom .. "." .. f[1], "",
        pandoc.Attr("", {"telecharger", "telecharger-" .. f[1]}, {download = ""})))
    end
  end
  if #liens == 0 then return nil end
  local inl = {pandoc.Str("Télécharger ce chapitre :"), pandoc.Space()}
  for i, l in ipairs(liens) do
    if i > 1 then table.insert(inl, pandoc.Space()) end
    table.insert(inl, l)
  end
  local bloc = pandoc.Div({pandoc.Para(inl)}, pandoc.Attr("", {"telechargements"}))
  -- juste après le bloc des auteurs, sinon en tête du chapitre
  for i, b in ipairs(doc.blocks) do
    if b.t == "Div" and b.classes:includes("auteurs") then
      doc.blocks:insert(i + 1, bloc)
      return doc
    end
  end
  doc.blocks:insert(1, bloc)
  return doc
end
