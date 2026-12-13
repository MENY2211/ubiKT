-- Mejores zonas para un giro (ejemplo: papeleria, SCIAN 465311)
SELECT p.h3,
       round(p.pob_2025)           AS poblacion,
       coalesce(c.competidores, 0) AS competidores,
       round(p.pob_2025 / (coalesce(c.competidores, 0) + 1)) AS oportunidad
FROM ubikt.hex_poblacion p
LEFT JOIN ubikt.hex_competencia c
  ON c.h3 = p.h3 AND c.codigo_act = '465311'
ORDER BY oportunidad DESC
LIMIT 5;