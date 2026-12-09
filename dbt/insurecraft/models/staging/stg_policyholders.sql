-- One row per policy: rebuild clean_policyholders() from week 3 in SQL.
-- Macros that already exist: {{ tidy('column') }} and {{ normalise_postcode('column') }} (see macros/).
-- raw_policyholders has a _source_row column: use it to keep the FIRST row for each policy_id.
-- Output columns: policy_id, product, postcode. Names and dates of birth must not leave this model.

select 1 as todo  -- TODO: replace this line
