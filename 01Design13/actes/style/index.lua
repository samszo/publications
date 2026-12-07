-- Index de fin d'ouvrage (PDF) : chaque forme listée dans index_termes.yml
-- reçoit une marque \index{Entrée}. Les titres, légendes, notes et bibliographies sont exclus.
local terms = {}
local function load()
  -- le html est rendu depuis le dossier du chapitre, le pdf depuis la racine du projet
  local dir = quarto and quarto.project and quarto.project.directory
  local f = io.open("index_termes.yml") or (dir and io.open(dir .. "/index_termes.yml")) or io.open("../index_termes.yml")
  if not f then return end
  for line in f:lines() do
    local key, vals = line:match('^"(.-)":%s*%[(.*)%]')
    if key then
      for v in vals:gmatch("[^,]+") do
        v = v:gsub("^%s+", ""):gsub("%s+$", "")
        local words = {}
        for w in v:gmatch("%S+") do table.insert(words, pandoc.text.lower(w)) end
        table.insert(terms, {key = key, words = words})
      end
    end
  end
  table.sort(terms, function(a, b) return #a.words > #b.words end)
end
load()
local function clean(s) return pandoc.text.lower(s:gsub("[%.,;:!%?»«%)%(]", ""):gsub("’", "'")) end
local function matchword(tok, w)
  local c = clean(tok); local wl = w:gsub("’", "'")
  return c == wl or c == wl .. "s" or c == wl .. "x" or c:match("^l'" .. wl:gsub("%-", "%%-") .. "s?$") or c:match("^d'" .. wl:gsub("%-", "%%-") .. "s?$")
end
local accents = {["É"]="E",["é"]="e",["è"]="e",["ê"]="e",["à"]="a",["â"]="a",["î"]="i",["ô"]="o",["ù"]="u",["û"]="u",["ç"]="c",["'"]=""}
local function sortkey(s)
  for a, b in pairs(accents) do s = s:gsub(a, b) end
  return s
end
-- « Entrée!Sous-entrée » -> « Entree@Entrée!Sous-entree@Sous-entrée » (tri sans accents)
local function escape(k)
  local parts = {}
  for p in k:gmatch("[^!]+") do
    local sk = sortkey(p)
    table.insert(parts, sk == p and p or (sk .. "@" .. p))
  end
  return table.concat(parts, "!")
end
local function mark(inlines)
  local out, i = pandoc.List(), 1
  while i <= #inlines do
    local el = inlines[i]; local done = false
    if el.t == "Str" then
      for _, t in ipairs(terms) do
        local j, k, ok = i, 1, true
        local last = i
        while k <= #t.words do
          local e = inlines[j]
          if not e or e.t ~= "Str" or not matchword(e.text, t.words[k]) then ok = false; break end
          last = j; k = k + 1
          if k <= #t.words then
            if inlines[j + 1] and inlines[j + 1].t == "Space" then j = j + 2 else ok = false; break end
          end
        end
        if ok then
          if FORMAT:match("html") then
            -- html : le terme est entouré d'un span repéré par outils/index_html.py
            nidx = nidx + 1
            local mots = pandoc.List()
            for x = i, last do mots:insert(inlines[x]) end
            out:insert(pandoc.Span(mots, pandoc.Attr("idx-" .. nidx, {"idx"}, {entree = t.key})))
          else
            for x = i, last do out:insert(inlines[x]) end
            out:insert(pandoc.RawInline("latex", "\\index{" .. escape(t.key) .. "}"))
          end
          i = last + 1; done = true; break
        end
      end
    end
    if not done then out:insert(el); i = i + 1 end
  end
  return out
end
local skip = false
nidx = 0
return {{
  Pandoc = function(doc)
    if not (FORMAT:match("latex") or FORMAT:match("html")) or #terms == 0 then return nil end
    local blocks = pandoc.List()
    for _, b in ipairs(doc.blocks) do
      if b.t == "Header" then skip = b.classes:includes("bibliographie") or b.level == 1 and false end
      if b.t == "Header" and b.level == 1 then skip = false end
      if not skip and (b.t == "Para" or b.t == "Plain") then
        b.content = mark(b.content)
      elseif not skip and b.t ~= "Header" then
        b = b:walk({ Para = function(p) p.content = mark(p.content); return p end })
      end
      blocks:insert(b)
    end
    doc.blocks = blocks; return doc
  end
}}
