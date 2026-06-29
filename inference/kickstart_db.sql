-- Seleziona il database creato
USE lisdDB;

-- 1. POPOLAMENTO CATEGORIE (28 Categorie)
INSERT INTO category (name) VALUES 
-- Albero 1: animali
('animali'),
('mammiferi'), ('cani'), ('gatti'), ('cavalli'),
('uccelli'), ('rapaci'), ('passeriformi'),
('rettili'), ('serpenti'), ('lucertole'),

-- Albero 2: tecnologie
('tecnologie'),
('informatiche'), ('hardware'), ('software'),
('elettroniche'), ('smartphone'), ('televisori'),

-- Albero 3: cibi
('cibi'),
('frutti'), ('agrumi'), ('frutti_rossi'),
('verdure'), ('ortaggi_a_foglia'), ('tuberi'),
('bevande'), ('bevande_calde'), ('bevande_fredde');

-- 2. POPOLAMENTO GERARCHIA
INSERT INTO hierarchy (subcategory, supercategory) VALUES 
-- Gerarchia animali
('mammiferi', 'animali'),
('cani', 'mammiferi'),
('gatti', 'mammiferi'),
('cavalli', 'mammiferi'),
('uccelli', 'animali'),
('rapaci', 'uccelli'),
('passeriformi', 'uccelli'),
('rettili', 'animali'),
('serpenti', 'rettili'),
('lucertole', 'rettili'),

-- Gerarchia tecnologie
('informatiche', 'tecnologie'),
('hardware', 'informatiche'),
('software', 'informatiche'),
('elettroniche', 'tecnologie'),
('smartphone', 'elettroniche'),
('televisori', 'elettroniche'),

-- Gerarchia cibi
('frutti', 'cibi'),
('agrumi', 'frutti'),
('frutti_rossi', 'frutti'),
('verdure', 'cibi'),
('ortaggi_a_foglia', 'verdure'),
('tuberi', 'verdure'),
('bevande', 'cibi'),
('bevande_calde', 'bevande'),
('bevande_fredde', 'bevande');

-- 3. POPOLAMENTO PAROLE (129 Parole)
INSERT INTO word (token, category) VALUES 
-- Parole per animali (Radice)
('regno', 'animali'), ('organismo', 'animali'), ('respiro', 'animali'), ('vita', 'animali'),
('placenta', 'mammiferi'), ('pelo', 'mammiferi'), ('ghiandole', 'mammiferi'), ('viviparo', 'mammiferi'),
('pastore', 'cani'), ('segugio', 'cani'), ('levriero', 'cani'), ('terrier', 'cani'), ('molossoide', 'cani'),
('siamese', 'gatti'), ('persiano', 'gatti'), ('soriano', 'gatti'), ('bengala', 'gatti'), ('certosino', 'gatti'),
('purosangue', 'cavalli'), ('pony', 'cavalli'), ('stallone', 'cavalli'), ('puledro', 'cavalli'), ('trotto', 'cavalli'),
('piume', 'uccelli'), ('becco', 'uccelli'), ('ali', 'uccelli'), ('volo', 'uccelli'),
('aquila', 'rapaci'), ('falco', 'rapaci'), ('gufo', 'rapaci'), ('sparviero', 'rapaci'), ('poiana', 'rapaci'),
('passero', 'passeriformi'), ('rondine', 'passeriformi'), ('usignolo', 'passeriformi'), ('corvo', 'passeriformi'), ('merlo', 'passeriformi'),
('squame', 'rettili'), ('sanguefreddo', 'rettili'), ('muta', 'rettili'), ('oviparo', 'rettili'),
('vipera', 'serpenti'), ('pitone', 'serpenti'), ('cobra', 'serpenti'), ('boa', 'serpenti'), ('anaconda', 'serpenti'),
('geco', 'lucertole'), ('iguana', 'lucertole'), ('camaleonte', 'lucertole'), ('varano', 'lucertole'), ('drago', 'lucertole'),

-- Parole per tecnologie (Radice)
('innovazione', 'tecnologie'), ('progresso', 'tecnologie'), ('futuro', 'tecnologie'), ('digitale', 'tecnologie'),
('bit', 'informatiche'), ('byte', 'informatiche'), ('algoritmo', 'informatiche'), ('rete', 'informatiche'),
('cpu', 'hardware'), ('ram', 'hardware'), ('motherboard', 'hardware'), ('gpu', 'hardware'), ('alimentatore', 'hardware'),
('os', 'software'), ('app', 'software'), ('script', 'software'), ('database', 'software'), ('compilatore', 'software'),
('circuito', 'elettroniche'), ('transistor', 'elettroniche'), ('resistore', 'elettroniche'), ('led', 'elettroniche'), ('chip', 'elettroniche'),
('touchscreen', 'smartphone'), ('batteria', 'smartphone'), ('fotocamera', 'smartphone'), ('5g', 'smartphone'), ('appstore', 'smartphone'),
('oled', 'televisori'), ('qled', 'televisori'), ('4k', 'televisori'), ('telecomando', 'televisori'), ('antenna', 'televisori'),

-- Parole per cibi (Radice)
('nutrizione', 'cibi'), ('sapore', 'cibi'), ('gusto', 'cibi'), ('pasto', 'cibi'),
('seme', 'frutti'), ('polpa', 'frutti'), ('dolce', 'frutti'), ('frutteto', 'frutti'),
('limone', 'agrumi'), ('arancia', 'agrumi'), ('pompelmo', 'agrumi'), ('mandarino', 'agrumi'), ('cedro', 'agrumi'),
('fragola', 'frutti_rossi'), ('lampone', 'frutti_rossi'), ('mirtillo', 'frutti_rossi'), ('mora', 'frutti_rossi'), ('ribes', 'frutti_rossi'),
('orto', 'verdure'), ('radice', 'verdure'), ('salute', 'verdure'), ('insalata', 'verdure'),
('lattuga', 'ortaggi_a_foglia'), ('spinacio', 'ortaggi_a_foglia'), ('cavolo', 'ortaggi_a_foglia'), ('bietola', 'ortaggi_a_foglia'), ('cicoria', 'ortaggi_a_foglia'),
('patata', 'tuberi'), ('topinambur', 'tuberi'), ('manioca', 'tuberi'), ('igname', 'tuberi'), ('batata', 'tuberi'),
('liquido', 'bevande'), ('dissetante', 'bevande'), ('bicchiere', 'bevande'), ('sorso', 'bevande'),
('caffe', 'bevande_calde'), ('the', 'bevande_calde'), ('tisana', 'bevande_calde'), ('cioccolata', 'bevande_calde'), ('camomilla', 'bevande_calde'),
('cola', 'bevande_fredde'), ('aranciata', 'bevande_fredde'), ('limonata', 'bevande_fredde'), ('ghiaccio', 'bevande_fredde'), ('frappe', 'bevande_fredde');