#!/bin/bash

sudo mysql << EOF 
DROP DATABASE IF EXISTS lisdDB;

DROP USER IF EXISTS 'www'@'localhost';

-- Ripristina il controllo sui trigger al valore predefinito di sicurezza (0 = disattivato)
SET GLOBAL log_bin_trust_function_creators = 0;

FLUSH PRIVILEGES; 
EOF