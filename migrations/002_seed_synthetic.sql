INSERT INTO evals.datasets (dataset_id,version) VALUES ('synthetic-foundation','1') ON CONFLICT DO NOTHING;
INSERT INTO evals.cases VALUES ('synthetic-foundation','1','e01','{"actual":"2"}','{"expected":"2"}') ON CONFLICT DO NOTHING;
