-- =========
-- TABLES
-- =========
CREATE TABLE IF NOT EXISTS dim_setting (
  setting_id BIGSERIAL PRIMARY KEY,
  setting TEXT NOT NULL,
  iso3 TEXT,
  whoreg6 TEXT,
  wbincome2025 TEXT,
  UNIQUE (setting, iso3, whoreg6, wbincome2025)
);

CREATE TABLE IF NOT EXISTS dim_indicator (
  indicator_id BIGSERIAL PRIMARY KEY,
  indicator_abbr TEXT,
  indicator_name TEXT,
  indicator_scale TEXT,
  UNIQUE (indicator_abbr, indicator_name, indicator_scale)
);

CREATE TABLE IF NOT EXISTS dim_breakdown (
  breakdown_id BIGSERIAL PRIMARY KEY,
  dimension TEXT,
  subgroup TEXT,
  UNIQUE (dimension, subgroup)
);

CREATE TABLE IF NOT EXISTS fact_tb_metrics (
  setting_id BIGINT NOT NULL REFERENCES dim_setting(setting_id),
  indicator_id BIGINT NOT NULL REFERENCES dim_indicator(indicator_id),
  breakdown_id BIGINT NOT NULL REFERENCES dim_breakdown(breakdown_id),
  date TEXT,
  source TEXT,
  estimate DOUBLE PRECISION,
  se DOUBLE PRECISION,
  ci_lb DOUBLE PRECISION,
  ci_ub DOUBLE PRECISION,
  population DOUBLE PRECISION,
  PRIMARY KEY (setting_id, indicator_id, breakdown_id, date, source)
);

-- =========
-- MERGE DIMS
-- =========

MERGE INTO dim_setting t
USING (
  SELECT DISTINCT
    setting::text AS setting,
    iso3::text AS iso3,
    whoreg6::text AS whoreg6,
    wbincome2025::text AS wbincome2025
  FROM stg_dim_setting
) s
ON (
  t.setting = s.setting
  AND t.iso3 IS NOT DISTINCT FROM s.iso3
  AND t.whoreg6 IS NOT DISTINCT FROM s.whoreg6
  AND t.wbincome2025 IS NOT DISTINCT FROM s.wbincome2025
)
WHEN NOT MATCHED THEN
  INSERT (setting, iso3, whoreg6, wbincome2025)
  VALUES (s.setting, s.iso3, s.whoreg6, s.wbincome2025);

MERGE INTO dim_indicator t
USING (
  SELECT DISTINCT
    indicator_abbr::text AS indicator_abbr,
    indicator_name::text AS indicator_name,
    indicator_scale::text AS indicator_scale
  FROM stg_dim_indicator
) s
ON (
  t.indicator_abbr IS NOT DISTINCT FROM s.indicator_abbr
  AND t.indicator_name IS NOT DISTINCT FROM s.indicator_name
  AND t.indicator_scale IS NOT DISTINCT FROM s.indicator_scale
)
WHEN NOT MATCHED THEN
  INSERT (indicator_abbr, indicator_name, indicator_scale)
  VALUES (s.indicator_abbr, s.indicator_name, s.indicator_scale);

MERGE INTO dim_breakdown t
USING (
  SELECT DISTINCT
    dimension::text AS dimension,
    subgroup::text AS subgroup
  FROM stg_dim_breakdown
) s
ON (
  t.dimension IS NOT DISTINCT FROM s.dimension
  AND t.subgroup IS NOT DISTINCT FROM s.subgroup
)
WHEN NOT MATCHED THEN
  INSERT (dimension, subgroup)
  VALUES (s.dimension, s.subgroup);

-- =========
-- MERGE FACT
-- =========

MERGE INTO fact_tb_metrics t
USING (
  SELECT
    ds.setting_id,
    di.indicator_id,
    db.breakdown_id,
    f.date::text   AS date,
    f.source::text AS source,
    f.estimate::double precision AS estimate,
    f.se::double precision       AS se,
    f.ci_lb::double precision    AS ci_lb,
    f.ci_ub::double precision    AS ci_ub,
    f.population::double precision AS population
  FROM stg_fact_tb_metrics f
  JOIN dim_setting ds
    ON ds.setting = f.setting::text
   AND ds.iso3 IS NOT DISTINCT FROM f.iso3::text
   AND ds.whoreg6 IS NOT DISTINCT FROM f.whoreg6::text
   AND ds.wbincome2025 IS NOT DISTINCT FROM f.wbincome2025::text
  JOIN dim_indicator di
    ON di.indicator_abbr IS NOT DISTINCT FROM f.indicator_abbr::text
   AND di.indicator_name IS NOT DISTINCT FROM f.indicator_name::text
   AND di.indicator_scale IS NOT DISTINCT FROM f.indicator_scale::text
  JOIN dim_breakdown db
    ON db.dimension IS NOT DISTINCT FROM f.dimension::text
   AND db.subgroup IS NOT DISTINCT FROM f.subgroup::text
) s
ON (
  t.setting_id = s.setting_id
  AND t.indicator_id = s.indicator_id
  AND t.breakdown_id = s.breakdown_id
  AND t.date IS NOT DISTINCT FROM s.date
  AND t.source IS NOT DISTINCT FROM s.source
)
WHEN MATCHED THEN UPDATE SET
  estimate = s.estimate,
  se = s.se,
  ci_lb = s.ci_lb,
  ci_ub = s.ci_ub,
  population = s.population
WHEN NOT MATCHED THEN
  INSERT (setting_id, indicator_id, breakdown_id, date, source, estimate, se, ci_lb, ci_ub, population)
  VALUES (s.setting_id, s.indicator_id, s.breakdown_id, s.date, s.source, s.estimate, s.se, s.ci_lb, s.ci_ub, s.population);
