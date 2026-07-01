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
('frutti'), ('agrumi'), ('frutti rossi'),
('verdure'), ('ortaggi a foglia'), ('tuberi'),
('bevande'), ('bevande calde'), ('bevande fredde');

-- 2. POPOLAMENTO GERARCHIA
INSERT INTO hierarchy (subcategory, supercategory) VALUES 
-- Gerarchia animali
('animali', NULL),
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
('tecnologie', NULL),
('informatiche', 'tecnologie'),
('hardware', 'informatiche'),
('software', 'informatiche'),
('elettroniche', 'tecnologie'),
('smartphone', 'elettroniche'),
('televisori', 'elettroniche'),

-- Gerarchia cibi
('cibi', NULL),
('frutti', 'cibi'),
('agrumi', 'frutti'),
('frutti rossi', 'frutti'),
('verdure', 'cibi'),
('ortaggi a foglia', 'verdure'),
('tuberi', 'verdure'),
('bevande', 'cibi'),
('bevande calde', 'bevande'),
('bevande fredde', 'bevande');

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
('fragola', 'frutti rossi'), ('lampone', 'frutti rossi'), ('mirtillo', 'frutti rossi'), ('mora', 'frutti rossi'), ('ribes', 'frutti rossi'),
('orto', 'verdure'), ('radice', 'verdure'), ('salute', 'verdure'), ('insalata', 'verdure'),
('lattuga', 'ortaggi a foglia'), ('spinacio', 'ortaggi a foglia'), ('cavolo', 'ortaggi a foglia'), ('bietola', 'ortaggi a foglia'), ('cicoria', 'ortaggi a foglia'),
('patata', 'tuberi'), ('topinambur', 'tuberi'), ('manioca', 'tuberi'), ('igname', 'tuberi'), ('batata', 'tuberi'),
('liquido', 'bevande'), ('dissetante', 'bevande'), ('bicchiere', 'bevande'), ('sorso', 'bevande'),
('caffe', 'bevande calde'), ('the', 'bevande calde'), ('tisana', 'bevande calde'), ('cioccolata', 'bevande calde'), ('camomilla', 'bevande calde'),
('cola', 'bevande fredde'), ('aranciata', 'bevande fredde'), ('limonata', 'bevande fredde'), ('ghiaccio', 'bevande fredde'), ('frappe', 'bevande fredde');