WITH source_status AS (
    SELECT
        OrderID,
        CASE
            WHEN DeliveryDate <= PromisedDate AND OrderedQty = DeliveredQty THEN 1
            ELSE 0
        END AS source_ok
    FROM source_orders
),
received_status AS (
    SELECT
        OrderID,
        CASE
            WHEN DeliveryDate <= PromisedDate AND OrderedQty = DeliveredQty THEN 1
            ELSE 0
        END AS received_ok
    FROM received_orders
)
SELECT
    s.OrderID,
    s.source_ok,
    r.received_ok
FROM source_status AS s
JOIN received_status AS r
    ON s.OrderID = r.OrderID
WHERE s.source_ok != r.received_ok;
