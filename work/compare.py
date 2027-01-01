FIELDS = (
    "Region",
    "ProductID",
    "PromisedDate",
    "DeliveryDate",
    "OrderedQty",
    "DeliveredQty",
)
REQUIRED_COLUMNS = ("OrderID",) + FIELDS


def _validate_order_id(raw_id):
    if not isinstance(raw_id, str) or not raw_id.strip():
        raise ValueError("OrderID must be a non-blank string.")
    if raw_id != raw_id.strip():
        raise ValueError(f"OrderID contains leading or trailing whitespace: {raw_id!r}")
    return raw_id


def _index_orders(rows):
    indexed = {}
    for row in rows:
        missing = [col for col in REQUIRED_COLUMNS if col not in row]
        if missing:
            raise ValueError(f"Missing required column(s): {', '.join(missing)}")

        order_id = _validate_order_id(row["OrderID"])
        if order_id in indexed:
            raise ValueError(f"Duplicate OrderID found: {order_id}")
        indexed[order_id] = row
    return indexed


def validate_orders(source, received):
    """Validate schema, IDs, duplicates, and ID-set parity for both inputs."""
    source_by_id = _index_orders(source)
    received_by_id = _index_orders(received)

    if source_by_id.keys() != received_by_id.keys():
        raise ValueError("Source and received OrderID sets do not match.")

    return source_by_id, received_by_id


def compare(source, received):
    """Return one (OrderID, field, before, after) tuple per changed value.
    Both inputs are lists of dictionaries. All values are strings.
    Raise ValueError for duplicate, blank, padded, or mismatched IDs,
    or missing required columns.
    """
    source_by_id, received_by_id = validate_orders(source, received)

    changes = []
    for order_id in sorted(source_by_id):
        src_row = source_by_id[order_id]
        rcv_row = received_by_id[order_id]
        for field in FIELDS:
            before = src_row[field]
            after = rcv_row[field]
            if before != after:
                changes.append((order_id, field, before, after))

    return changes
