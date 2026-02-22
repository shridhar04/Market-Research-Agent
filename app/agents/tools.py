from langchain_core.tools import tool


@tool
def market_signal_tool(query: str) -> str:
    """Returns synthetic market signal snippets for quick-commerce research queries."""
    return (
        f"Signals for '{query}': Delivery fee sensitivity is increasing in metro users; "
        "late-night basket size is growing; assortment depth in fresh produce impacts retention."
    )


@tool
def competitor_snapshot_tool(competitor: str) -> str:
    """Returns synthetic competitor intelligence if live connectors are not configured yet."""
    snapshots = {
        "blinkit": "Blinkit is pushing private label bundles and 10-minute promise in dense micro-markets.",
        "zepto": "Zepto is driving subscriptions for free delivery and expanding fresh category SKUs.",
        "swiggy instamart": "Instamart is leveraging food-app cross-sell and loyalty points integration.",
    }
    return snapshots.get(
        competitor.strip().lower(),
        f"No live feed configured for {competitor}; run external crawlers for latest competitive updates.",
    )
