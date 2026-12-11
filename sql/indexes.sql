-- for department filtering
CREATE INDEX IF NOT EXISTS idx_documents_department ON documents(department);

-- for type filtering
CREATE INDEX IF NOT EXISTS idx_documents_document_type ON documents(document_type);

-- for date range queries
CREATE INDEX IF NOT EXISTS idx_documents_publication_date ON documents(publication_date);

-- for access control filtering
CREATE INDEX IF NOT EXISTS idx_documents_access_level ON documents(access_level);

-- for multi-condition filters
CREATE INDEX IF NOT EXISTS idx_documents_composite ON documents(department, document_type, publication_date);

-- for joining chunks to documents
CREATE INDEX IF NOT EXISTS idx_chunks_document_id ON document_chunks(document_id);

-- for ordered chunk retrieval
CREATE INDEX IF NOT EXISTS idx_chunks_document_index ON document_chunks(document_id, chunk_index);

-- for query-based log lookup
CREATE INDEX IF NOT EXISTS idx_retrieval_logs_query ON retrieval_logs(query_id);

-- for recent queries
CREATE INDEX IF NOT EXISTS idx_queries_created ON queries(created_at DESC);

-- for feedback lookup
CREATE INDEX IF NOT EXISTS idx_feedback_query ON feedback(query_id);
