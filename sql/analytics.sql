-- 1. Document count by department (GROUP BY)
SELECT department, COUNT(*) AS document_count
FROM documents
GROUP BY department;

-- 2. Document count by type with HAVING >= 2
SELECT document_type, COUNT(*) AS doc_count
FROM documents
GROUP BY document_type
HAVING COUNT(*) >= 2;

-- 3. Recently published documents (last 365 days, date function)
SELECT title, publication_date
FROM documents
WHERE publication_date >= CURRENT_DATE - INTERVAL '365 days';

-- 4. Most frequently retrieved documents (JOIN queries + retrieval_logs, aggregate)
SELECT d.title, COUNT(rl.log_id) AS retrieval_count
FROM documents d
JOIN document_chunks dc ON d.document_id = dc.document_id
JOIN queries q ON q.query_text ILIKE '%' || d.title || '%'
JOIN retrieval_logs rl ON q.query_id = rl.query_id
GROUP BY d.title
ORDER BY retrieval_count DESC;

-- 5. Average retrieval latency by configuration (aggregate, CASE)
SELECT 
    CASE 
        WHEN top_k <= 5 THEN 'Low Top-K'
        WHEN top_k <= 10 THEN 'Medium Top-K'
        ELSE 'High Top-K'
    END AS config_category,
    AVG(total_latency) AS avg_latency
FROM retrieval_logs
GROUP BY 
    CASE 
        WHEN top_k <= 5 THEN 'Low Top-K'
        WHEN top_k <= 10 THEN 'Medium Top-K'
        ELSE 'High Top-K'
    END;

-- 6. Retrieval statistics by document category (CTE, JOIN, GROUP BY)
WITH query_doc_mapping AS (
    SELECT q.query_id, d.department
    FROM queries q
    CROSS JOIN documents d
    WHERE d.department IS NOT NULL
)
SELECT qdm.department, COUNT(rl.log_id) as total_retrievals, AVG(rl.total_latency) as avg_latency
FROM query_doc_mapping qdm
JOIN retrieval_logs rl ON qdm.query_id = rl.query_id
GROUP BY qdm.department;

-- 7. Ranking documents by retrieval frequency using window functions (ROW_NUMBER, RANK)
WITH doc_stats AS (
    SELECT department, title, COUNT(*) AS ret_count
    FROM documents
    GROUP BY department, title
)
SELECT department, title, ret_count,
       RANK() OVER(PARTITION BY department ORDER BY ret_count DESC) as rank_in_dept,
       ROW_NUMBER() OVER(ORDER BY ret_count DESC) as overall_row_num
FROM doc_stats;

-- 8. Candidate filtering with multiple metadata constraints (subquery, multi-condition WHERE)
SELECT title, department, publication_date
FROM documents
WHERE document_id IN (
    SELECT document_id 
    FROM document_tags dt 
    JOIN metadata_tags mt ON dt.tag_id = mt.tag_id 
    WHERE mt.tag_name = 'important'
)
AND department = 'HR' 
AND access_level IN ('public', 'internal')
AND publication_date > '2023-01-01';

-- 9. Document access distribution (CASE, GROUP BY, percentage calculation)
SELECT access_level,
       COUNT(*) as level_count,
       (COUNT(*) * 100.0 / (SELECT COUNT(*) FROM documents)) as percentage
FROM documents
GROUP BY access_level;

-- 10. Comprehensive retrieval performance summary (CTE with window functions, ranking by latency)
WITH latency_stats AS (
    SELECT query_id, total_latency,
           AVG(total_latency) OVER() as global_avg,
           PERCENT_RANK() OVER(ORDER BY total_latency) as latency_percentile
    FROM retrieval_logs
)
SELECT query_id, total_latency, global_avg, latency_percentile
FROM latency_stats
WHERE latency_percentile > 0.9
ORDER BY total_latency DESC;
