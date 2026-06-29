-- Seleziona il database creato
USE lisdDB;

-- 1. POPOLAMENTO CATEGORIE (28 Categorie)
INSERT INTO category (name) VALUES 
-- Albero 1: Animale
('Animale'),
('Mammifero'), ('Cane'), ('Gatto'), ('Cavallo'),
('Uccello'), ('Rapace'), ('Passeriforme'),
('Rettile'), ('Serpente'), ('Lucertola'),

-- Albero 2: Tecnologia
('Tecnologia'),
('Informatica'), ('Hardware'), ('Software'),
('Elettronica'), ('Smartphone'), ('Televisore'),

-- Albero 3: Cibo
('Cibo'),
('Frutta'), ('Agrume'), ('Frutto_Rosso'),
('Verdura'), ('Ortaggio_a_Foglia'), ('Tubero'),
('Bevanda'), ('Bevanda_Calda'), ('Bevanda_Fredda');

-- 2. POPOLAMENTO GERARCHIA
INSERT INTO hierarchy (subcategory, supercategory) VALUES 
-- Gerarchia Animale
('Mammifero', 'Animale'),
('Cane', 'Mammifero'),
('Gatto', 'Mammifero'),
('Cavallo', 'Mammifero'),
('Uccello', 'Animale'),
('Rapace', 'Uccello'),
('Passeriforme', 'Uccello'),
('Rettile', 'Animale'),
('Serpente', 'Rettile'),
('Lucertola', 'Rettile'),

-- Gerarchia Tecnologia
('Informatica', 'Tecnologia'),
('Hardware', 'Informatica'),
('Software', 'Informatica'),
('Elettronica', 'Tecnologia'),
('Smartphone', 'Elettronica'),
('Televisore', 'Elettronica'),

-- Gerarchia Cibo
('Frutta', 'Cibo'),
('Agrume', 'Frutta'),
('Frutto_Rosso', 'Frutta'),
('Verdura', 'Cibo'),
('Ortaggio_a_Foglia', 'Verdura'),
('Tubero', 'Verdura'),
('Bevanda', 'Cibo'),
('Bevanda_Calda', 'Bevanda'),
('Bevanda_Fredda', 'Bevanda');

-- 3. POPOLAMENTO PAROLE (129 Parole)
INSERT INTO word (token, category) VALUES 
-- Parole per Animale (Radice)
('regno', 'Animale'), ('organismo', 'Animale'), ('respiro', 'Animale'), ('vita', 'Animale'),
('placenta', 'Mammifero'), ('pelo', 'Mammifero'), ('ghiandole', 'Mammifero'), ('viviparo', 'Mammifero'),
('pastore', 'Cane'), ('segugio', 'Cane'), ('levriero', 'Cane'), ('terrier', 'Cane'), ('molossoide', 'Cane'),
('siamese', 'Gatto'), ('persiano', 'Gatto'), ('soriano', 'Gatto'), ('bengala', 'Gatto'), ('certosino', 'Gatto'),
('purosangue', 'Cavallo'), ('pony', 'Cavallo'), ('stallone', 'Cavallo'), ('puledro', 'Cavallo'), ('trotto', 'Cavallo'),
('piume', 'Uccello'), ('becco', 'Uccello'), ('ali', 'Uccello'), ('volo', 'Uccello'),
('aquila', 'Rapace'), ('falco', 'Rapace'), ('gufo', 'Rapace'), ('sparviero', 'Rapace'), ('poiana', 'Rapace'),
('passero', 'Passeriforme'), ('rondine', 'Passeriforme'), ('usignolo', 'Passeriforme'), ('corvo', 'Passeriforme'), ('merlo', 'Passeriforme'),
('squame', 'Rettile'), ('sanguefreddo', 'Rettile'), ('muta', 'Rettile'), ('oviparo', 'Rettile'),
('vipera', 'Serpente'), ('pitone', 'Serpente'), ('cobra', 'Serpente'), ('boa', 'Serpente'), ('anaconda', 'Serpente'),
('geco', 'Lucertola'), ('iguana', 'Lucertola'), ('camaleonte', 'Lucertola'), ('varano', 'Lucertola'), ('drago', 'Lucertola'),

-- Parole per Tecnologia (Radice)
('innovazione', 'Tecnologia'), ('progresso', 'Tecnologia'), ('futuro', 'Tecnologia'), ('digitale', 'Tecnologia'),
('bit', 'Informatica'), ('byte', 'Informatica'), ('algoritmo', 'Informatica'), ('rete', 'Informatica'),
('cpu', 'Hardware'), ('ram', 'Hardware'), ('motherboard', 'Hardware'), ('gpu', 'Hardware'), ('alimentatore', 'Hardware'),
('os', 'Software'), ('app', 'Software'), ('script', 'Software'), ('database', 'Software'), ('compilatore', 'Software'),
('circuito', 'Elettronica'), ('transistor', 'Elettronica'), ('resistore', 'Elettronica'), ('led', 'Elettronica'), ('chip', 'Elettronica'),
('touchscreen', 'Smartphone'), ('batteria', 'Smartphone'), ('fotocamera', 'Smartphone'), ('5g', 'Smartphone'), ('appstore', 'Smartphone'),
('oled', 'Televisore'), ('qled', 'Televisore'), ('4k', 'Televisore'), ('telecomando', 'Televisore'), ('antenna', 'Televisore'),

-- Parole per Cibo (Radice)
('nutrizione', 'Cibo'), ('sapore', 'Cibo'), ('gusto', 'Cibo'), ('pasto', 'Cibo'),
('seme', 'Frutta'), ('polpa', 'Frutta'), ('dolce', 'Frutta'), ('frutteto', 'Frutta'),
('limone', 'Agrume'), ('arancia', 'Agrume'), ('pompelmo', 'Agrume'), ('mandarino', 'Agrume'), ('cedro', 'Agrume'),
('fragola', 'Frutto_Rosso'), ('lampone', 'Frutto_Rosso'), ('mirtillo', 'Frutto_Rosso'), ('mora', 'Frutto_Rosso'), ('ribes', 'Frutto_Rosso'),
('orto', 'Verdura'), ('radice', 'Verdura'), ('salute', 'Verdura'), ('insalata', 'Verdura'),
('lattuga', 'Ortaggio_a_Foglia'), ('spinacio', 'Ortaggio_a_Foglia'), ('cavolo', 'Ortaggio_a_Foglia'), ('bietola', 'Ortaggio_a_Foglia'), ('cicoria', 'Ortaggio_a_Foglia'),
('patata', 'Tubero'), ('topinambur', 'Tubero'), ('manioca', 'Tubero'), ('igname', 'Tubero'), ('batata', 'Tubero'),
('liquido', 'Bevanda'), ('dissetante', 'Bevanda'), ('bicchiere', 'Bevanda'), ('sorso', 'Bevanda'),
('caffe', 'Bevanda_Calda'), ('the', 'Bevanda_Calda'), ('tisana', 'Bevanda_Calda'), ('cioccolata', 'Bevanda_Calda'), ('camomilla', 'Bevanda_Calda'),
('cola', 'Bevanda_Fredda'), ('aranciata', 'Bevanda_Fredda'), ('limonata', 'Bevanda_Fredda'), ('ghiaccio', 'Bevanda_Fredda'), ('frappe', 'Bevanda_Fredda');