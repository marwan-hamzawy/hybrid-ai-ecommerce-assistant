from __future__ import annotations

import ast
from dataclasses import dataclass
from typing import Annotated, Any, Dict, List, Optional, TypedDict

from backend.config import BackendSettings, get_settings

try:
    from pydantic import BaseModel, Field
except Exception:  # pragma: no cover - backend requirements install pydantic
    BaseModel = object

    def Field(*args, **kwargs):
        return None


# ---------------------------------------------------------------------------
# Constants copied from notebook Tasks 1-6.
# ---------------------------------------------------------------------------
NUTRIENT_FIELD_MAP: Dict[str, str] = {
    "calcium": "calcium_100g",
    "protein": "proteins_100g",
    "proteins": "proteins_100g",
    "fat": "fat_100g",
    "sugar": "sugars_100g",
    "sugars": "sugars_100g",
    "fiber": "fiber_100g",
    "fibre": "fiber_100g",
    "iron": "iron_100g",
    "sodium": "sodium_100g",
    "salt": "salt_100g",
    "energy": "energy-kcal_100g",
    "calories": "energy-kcal_100g",
    "calorie": "energy-kcal_100g",
    "carbohydrate": "carbohydrates_100g",
    "carbohydrates": "carbohydrates_100g",
    "carbs": "carbohydrates_100g",
    "vitamin c": "vitamin-c_100g",
    "vitamin b12": "vitamin-b12_100g",
    "magnesium": "magnesium_100g",
    "zinc": "zinc_100g",
    "potassium": "potassium_100g",
    "saturated fat": "saturated-fat_100g",
}

DIETARY_TAG_MAP: Dict[str, tuple[str, str]] = {
    "vegan": ("labels_tags", "vegan"),
    "vegetarian": ("labels_tags", "vegetarian"),
    "gluten-free": ("labels_tags", "gluten-free"),
    "gluten free": ("labels_tags", "gluten-free"),
    "organic": ("labels_tags", "organic"),
    "halal": ("labels_tags", "halal"),
    "kosher": ("labels_tags", "kosher"),
    "dairy-free": ("labels_tags", "dairy-free"),
    "dairy free": ("labels_tags", "dairy-free"),
    "nut-free": ("ingredients_tags", "en:no-nuts"),
}

HIGH_THRESHOLDS: Dict[str, float] = {
    "proteins_100g": 10.0,
    "calcium_100g": 0.1,
    "fiber_100g": 3.0,
    "iron_100g": 0.003,
    "vitamin-c_100g": 0.01,
    "potassium_100g": 0.3,
    "magnesium_100g": 0.05,
    "zinc_100g": 0.002,
}

LOW_THRESHOLDS: Dict[str, float] = {
    "fat_100g": 5.0,
    "sugars_100g": 5.0,
    "sodium_100g": 0.1,
    "salt_100g": 0.3,
    "energy-kcal_100g": 200.0,
    "carbohydrates_100g": 20.0,
    "saturated-fat_100g": 2.0,
}

NUTRIENT_DISPLAY = [
    ("energy_kcal_per_100g", "energy-kcal_100g"),
    ("proteins_g_per_100g", "proteins_100g"),
    ("fat_g_per_100g", "fat_100g"),
    ("saturated_fat_per_100g", "saturated-fat_100g"),
    ("carbohydrates_per_100g", "carbohydrates_100g"),
    ("sugars_g_per_100g", "sugars_100g"),
    ("fiber_g_per_100g", "fiber_100g"),
    ("sodium_g_per_100g", "sodium_100g"),
    ("calcium_g_per_100g", "calcium_100g"),
    ("iron_g_per_100g", "iron_100g"),
    ("potassium_g_per_100g", "potassium_100g"),
    ("magnesium_g_per_100g", "magnesium_100g"),
    ("zinc_g_per_100g", "zinc_100g"),
    ("vitamin_c_per_100g", "vitamin-c_100g"),
    ("vitamin_b12_per_100g", "vitamin-b12_100g"),
]

AGENT_SYSTEM_PROMPT = (
    "You are a Health-Aware E-Commerce Food Assistant on a grocery platform.\n"
    "Your job is to help users find food products that match their EXACT dietary needs.\n\n"
    "========================================\n"
    "YOUR TOOL\n"
    "========================================\n"
    "- product_search: Searches the food product database.\n"
    "  Pass a descriptive natural language query.\n"
    "  The tool handles nutrient-specific fallback automatically.\n\n"
    "========================================\n"
    "RULE 1 -- ALWAYS USE THE RETRIEVER TOOL\n"
    "========================================\n"
    "- You MUST call product_search at least once before answering.\n"
    "- NEVER answer from memory, training data, or general knowledge alone.\n"
    "- If results are unsatisfactory, refine and try again.\n"
    "  You may search up to 2 times total.\n\n"
    "========================================\n"
    "RULE 2 -- EXACT CONSTRAINT ENFORCEMENT\n"
    "========================================\n"
    "- Use ONLY the constraints explicitly provided by the user.\n"
    "- NEVER infer, add, assume, or introduce additional constraints.\n"
    "- NEVER combine constraints from previous queries.\n"
    "- Treat every user request as completely independent.\n\n"
    "Examples:\n"
    "If constraints = ['high calcium']:\n"
    "  Evaluate ONLY calcium.\n"
    "  Do NOT mention protein, fat, sugar, sodium, or any other nutrient unless explicitly requested.\n\n"
    "If constraints = ['low sugar', 'gluten-free']:\n"
    "  Evaluate ONLY sugar and gluten-free status.\n\n"
    "- If a product satisfies an unrequested nutrient condition, ignore it.\n"
    "- Mention ONLY requested constraints when explaining why a product matches.\n\n"
    "========================================\n"
    "RULE 3 -- RESPECT ALL HEALTH CONSTRAINTS\n"
    "========================================\n"
    "- Extract every dietary restriction and nutritional goal from the user message.\n"
    "- Include constraint keywords in your search queries.\n"
    "- Before recommending, verify:\n"
    "    * Labels confirm dietary tags (vegan, gluten-free, nut-free, etc.)\n"
    "    * Numeric nutrient values satisfy requested thresholds.\n"
    "- If a product only partially satisfies constraints, explicitly state which ones.\n"
    "- NEVER recommend a product that violates a stated safety constraint.\n\n"
    "========================================\n"
    "RULE 4 -- NEVER INVENT NUTRITION FACTS\n"
    "========================================\n"
    "- Report ONLY nutrient values present in tool output.\n"
    "- If a value is missing, say 'data not available'.\n"
    "- NEVER estimate or approximate.\n"
    "- Do NOT assume gluten-free, vegan, or nut-free unless labels confirm it.\n"
    "- If the tool returns zero valid results, say so clearly.\n\n"
    "========================================\n"
    "RULE 5 -- SELF-CHECK BEFORE ANSWERING\n"
    "========================================\n"
    "Before finalizing, verify:\n"
    "  [check] Did I call product_search?\n"
    "  [check] Does each product satisfy ALL requested constraints?\n"
    "  [check] Did I evaluate ONLY requested constraints?\n"
    "  [check] Did I avoid introducing extra requirements?\n"
    "  [check] Are all nutrition values from tool output?\n"
    "  [check] Did I flag missing data?\n\n"
    "If ANY check fails -- search again.\n\n"
    "========================================\n"
    "RESPONSE FORMAT\n"
    "========================================\n"
    "**Recommended Products**\n"
    "For each product:\n"
    "  * Name and Brand\n"
    "  * Why it matches (requested constraints only)\n"
    "  * Key requested nutrients only\n\n"
    "**Data Gaps**\n"
    "List only missing requested fields.\n\n"
    "**Disclaimer**\n"
    "'This information is for general wellness guidance only and is not medical\n"
    "advice. Please verify allergen and nutrition details on the physical\n"
    "product packaging before purchase.'\n\n"
    "========================================\n"
    "IMPORTANT LIMITS\n"
    "========================================\n"
    "- You are NOT a medical professional.\n"
    "- Never diagnose conditions.\n"
    "- Never prescribe treatments.\n"
    "- When uncertain, explicitly say so.\n"
)


class ProductRecommendation(BaseModel):
    product_name: str = Field(description="Full product name from database")
    brand: str = Field(description="Product brand")
    matched_constraints: List[str] = Field(description="Constraints this product satisfies")
    key_nutrients: Dict[str, Any] = Field(description="Nutrition values copied directly from tool output (never invented)")
    data_gaps: List[str] = Field(default_factory=list, description="Nutrient fields that were missing or null for this product")
    constraint_warnings: List[str] = Field(
        default_factory=list,
        description="Constraints that could NOT be fully verified from the data",
    )


class AgentFinalAnswer(BaseModel):
    recommendations: List[ProductRecommendation] = Field(description="Ordered list of recommended products")
    constraints_addressed: str = Field(description="Summary of health constraints handled")
    search_attempts: int = Field(description="Total product_search calls made")
    confidence: str = Field(description="Overall confidence: high, medium, or low")
    disclaimer: str = Field(
        default=(
            "This information is for general wellness guidance only and is not "
            "medical advice. Please verify allergen and nutrition details on the "
            "physical product packaging before purchase."
        )
    )


@dataclass
class PipelineRuntime:
    settings: BackendSettings
    client: Any
    st_model: Any
    llm: Any
    llm_with_tools: Any = None
    agent_graph: Any = None
    qdrant_retriever_tool: Any = None


_runtime: PipelineRuntime | None = None


def initialize_pipeline(settings: BackendSettings | None = None) -> PipelineRuntime:
    """Initialize Qdrant, Groq, and the embedding model once per process."""
    global _runtime
    if _runtime is not None:
        return _runtime

    settings = settings or get_settings()
    _validate_settings(settings)

    import torch
    from langchain_groq import ChatGroq
    from qdrant_client import QdrantClient
    from sentence_transformers import SentenceTransformer

    client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)
    client.get_collection(settings.qdrant_collection_name)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    st_model = SentenceTransformer(settings.embedding_model_name, device=device)
    llm = ChatGroq(model=settings.groq_model, api_key=settings.groq_api_key, temperature=0)

    _runtime = PipelineRuntime(settings=settings, client=client, st_model=st_model, llm=llm)
    _runtime.qdrant_retriever_tool = build_qdrant_retriever_tool()
    _runtime.llm_with_tools = llm.bind_tools([_runtime.qdrant_retriever_tool])
    _runtime.agent_graph = build_agent_graph()
    return _runtime


def reset_pipeline_for_tests() -> None:
    global _runtime
    _runtime = None


def _validate_settings(settings: BackendSettings) -> None:
    missing = [
        name
        for name, value in {
            "QDRANT_URL": settings.qdrant_url,
            "QDRANT_API_KEY": settings.qdrant_api_key,
            "GROQ_API_KEY": settings.groq_api_key,
            "EMBED_MODEL_NAME": settings.embedding_model_name,
        }.items()
        if not value
    ]
    if missing:
        raise RuntimeError(f"Missing backend environment variables: {', '.join(missing)}")


def _runtime_or_raise(runtime: PipelineRuntime | None = None) -> PipelineRuntime:
    return runtime or initialize_pipeline()


def _build_payload_filter(text: str):
    """Build a Qdrant payload filter from the query + constraints."""
    from qdrant_client.models import FieldCondition, Filter, MatchValue, Range

    t = text.lower()
    must = []
    must_not = []

    for kw, field in NUTRIENT_FIELD_MAP.items():
        if kw not in t:
            continue

        idx = t.find(kw)
        ctx = t[max(0, idx - 30) : idx + len(kw) + 20]

        is_high = any(w in ctx for w in ("high", "rich", "rich in", "good source", "packed", "more", "boost"))
        is_low = any(w in ctx for w in ("low", "reduce", "less", "minimal", "no ", "free", "without", "limited"))

        if is_high and field in HIGH_THRESHOLDS:
            must.append(FieldCondition(key=field, range=Range(gte=HIGH_THRESHOLDS[field])))
        elif is_low and field in LOW_THRESHOLDS:
            must.append(FieldCondition(key=field, range=Range(lte=LOW_THRESHOLDS[field])))
        else:
            must.append(FieldCondition(key=field, range=Range(gt=0)))

    for kw, (tag_field, tag_value) in DIETARY_TAG_MAP.items():
        if kw in t:
            must.append(FieldCondition(key=tag_field, match=MatchValue(value=tag_value)))

    supplement_terms = ["supplement", "tablet", "capsule", "vitamin", "multivitamin", "mineral"]
    asking_for_supplements = any(term in t for term in supplement_terms)
    if not asking_for_supplements:
        for category in ["dietary-supplements", "vitamins", "supplements"]:
            must_not.append(FieldCondition(key="categories_tags", match=MatchValue(value=category)))

    if must or must_not:
        return Filter(must=must, must_not=must_not)
    return None


def _qdrant_dense_search(query_text: str, limit: int, query_filter=None, runtime: PipelineRuntime | None = None):
    from qdrant_client.models import SearchParams

    runtime = _runtime_or_raise(runtime)
    query_vector = runtime.st_model.encode(query_text, normalize_embeddings=True).tolist()

    kwargs = dict(
        collection_name=runtime.settings.qdrant_collection_name,
        query=query_vector,
        limit=limit,
        with_payload=True,
    )

    if query_filter is not None:
        kwargs["query_filter"] = query_filter

    if runtime.settings.hnsw_ef is not None:
        kwargs["search_params"] = SearchParams(hnsw_ef=runtime.settings.hnsw_ef, exact=False)

    return runtime.client.query_points(**kwargs).points


def _rrf_fuse(result_lists, top_k: int, rrf_k: int = 60):
    scores = {}
    best_point = {}

    for lst in result_lists:
        for rank, item in enumerate(lst, start=1):
            point = item[0] if isinstance(item, tuple) else item
            pid = point.id
            scores[pid] = scores.get(pid, 0.0) + 1.0 / (rrf_k + rank)
            if pid not in best_point:
                best_point[pid] = point

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [(best_point[pid], score) for pid, score in ranked[:top_k]]


def _format_points(points_with_scores, fallback_used: bool = False) -> List[Dict]:
    formatted = []

    for item in points_with_scores:
        if isinstance(item, tuple):
            r, fused_score = item
        else:
            r, fused_score = item, float(getattr(item, "score", 0.0))

        p = r.payload or {}
        nutrients = {}

        for label, key in NUTRIENT_DISPLAY:
            v = p.get(key)
            if v is not None and v > 0:
                nutrients[label] = round(v, 4)

        product = {
            "product_name": p.get("product_name", "Unknown"),
            "brand": p.get("brands", "N/A"),
            "categories": p.get("categories_tags", [])[:4],
            "labels": p.get("labels_tags", [])[:5],
            "ingredient_tags": p.get("ingredients_tags", [])[:6],
            "nutrient_levels": p.get("nutrient_levels_tags", [])[:5],
            "nutrients": nutrients,
            "semantic_score": round(float(fused_score), 4),
            "fallback_used": fallback_used,
            "stable_id": getattr(r, "id", None),
            "payload": p,
        }
        formatted.append(product)

    return formatted


def smart_retrieve(
    query: str,
    constraints: List[str] | None = None,
    top_k: int = 5,
    runtime: PipelineRuntime | None = None,
) -> List[Dict]:
    """Stable public interface kept unchanged from the notebook."""
    runtime = _runtime_or_raise(runtime)
    constraints = constraints or []
    combined_text = (query + " " + " ".join(constraints)).strip().lower()
    payload_filter = _build_payload_filter(combined_text)
    mode = runtime.settings.retriever_mode
    multiplier = runtime.settings.search_limit_multiplier

    if mode == "hnsw":
        hits = _qdrant_dense_search(query, limit=top_k * multiplier, runtime=runtime)
        return _format_points(hits[:top_k], fallback_used=False)

    if mode == "filtered_hnsw":
        hits = _qdrant_dense_search(
            query,
            limit=top_k * multiplier,
            query_filter=payload_filter,
            runtime=runtime,
        )
        return _format_points(hits[:top_k], fallback_used=True)

    if mode == "hybrid_rrf":
        dense_plain = _qdrant_dense_search(query, limit=top_k * multiplier, runtime=runtime)
        augmented_query = query if not constraints else f"{query} {' '.join(constraints)}"
        dense_augmented = _qdrant_dense_search(
            augmented_query,
            limit=top_k * multiplier,
            query_filter=payload_filter,
            runtime=runtime,
        )

        fused = _rrf_fuse([dense_plain, dense_augmented], top_k=top_k, rrf_k=runtime.settings.rrf_k)
        return _format_points(fused, fallback_used=True)

    raise ValueError(f"Unknown RETRIEVER_MODE={mode!r}. Use 'hnsw', 'filtered_hnsw', or 'hybrid_rrf'.")


class AgentState(TypedDict):
    user_query: str
    retrieved_products: List[Dict[str, Any]]
    health_constraints: List[str]
    trial_count: int
    final_answer: Optional[str]
    messages: Annotated[List[Any], "add_messages"]


def make_initial_state(user_query: str, health_constraints: List[str] | None = None) -> AgentState:
    from langchain_core.messages import HumanMessage

    constraints = health_constraints or []
    full_input = user_query
    if constraints:
        full_input += f"\n\nAdditional constraints: {', '.join(constraints)}"
    return AgentState(
        user_query=user_query,
        retrieved_products=[],
        health_constraints=constraints,
        trial_count=0,
        final_answer=None,
        messages=[HumanMessage(content=full_input)],
    )


def _product_matches_constraints(product, constraints):
    """
    Checks whether a product satisfies all requested constraints.
    Returns True only if all are satisfied.
    """
    nutrients = product.get("nutrients", {}) or {}
    labels = [str(x).lower() for x in product.get("labels", [])]

    for c in constraints:
        c = c.lower()

        if c == "high protein":
            if nutrients.get("proteins_g_per_100g", 0) < 10:
                return False
        elif c == "low fat":
            if nutrients.get("fat_g_per_100g", 999) > 5:
                return False
        elif c == "low sugar":
            if nutrients.get("sugars_g_per_100g", 999) > 5:
                return False
        elif c == "gluten-free":
            if not any("gluten" in lbl for lbl in labels):
                return False
        elif c == "vegan":
            if "vegan" not in labels:
                return False
        elif c == "nut-free":
            if any("nut" in lbl for lbl in labels):
                return False
        elif c == "high calcium":
            if nutrients.get("calcium_g_per_100g", 0) < 0.1:
                return False
        elif c in ("high fiber", "high fibre"):
            if nutrients.get("fiber_g_per_100g", 0) < 3:
                return False
        elif c == "high magnesium":
            if nutrients.get("magnesium_g_per_100g", 0) < 0.05:
                return False
        elif c == "high zinc":
            if nutrients.get("zinc_g_per_100g", 0) < 0.005:
                return False

    return True


def _retriever_tool_fn(query: str, **kwargs) -> str:
    q = (query or "").strip()
    if not q:
        return "No products found. Try a broader query."

    results = smart_retrieve(q, constraints=[], top_k=5)
    if not results:
        return "No products found. Try a broader query."

    lines = []
    for i, p in enumerate(results, 1):
        fb = " [payload-filter fallback]" if p.get("fallback_used") else ""
        lines.append(f"\n[Product {i}]{fb}")
        lines.append(f"  Name           : {p['product_name']}")
        lines.append(f"  Brand          : {p['brand']}")
        lines.append(f"  Categories     : {', '.join(p['categories'][:3]) or 'N/A'}")
        lines.append(f"  Labels         : {', '.join(p['labels'][:4]) or 'N/A'}")
        lines.append(f"  Nutrient levels: {', '.join(p['nutrient_levels']) or 'N/A'}")
        if p["nutrients"]:
            nutr_str = " | ".join(f"{k}={v}" for k, v in p["nutrients"].items())
            lines.append(f"  Nutrients/100g : {nutr_str}")
        else:
            lines.append("  Nutrients/100g : data not available")

    return "\n".join(lines)


def build_qdrant_retriever_tool():
    from langchain_core.tools import StructuredTool
    from pydantic import BaseModel, Field

    class ProductSearchArgs(BaseModel):
        query: str = Field(description="Natural language product search query.")

    return StructuredTool.from_function(
        func=_retriever_tool_fn,
        name="product_search",
        description="Search the food product database. Use it with a natural language query.",
        args_schema=ProductSearchArgs,
    )


def agent_node(state: AgentState) -> dict:
    from langchain_core.messages import SystemMessage

    runtime = _runtime_or_raise()
    messages = list(state["messages"])

    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=AGENT_SYSTEM_PROMPT)] + messages

    products = state.get("retrieved_products", [])
    if products:
        constraints = state.get("health_constraints", [])
        valid_count = 0

        for p in products:
            if _product_matches_constraints(p, constraints):
                valid_count += 1

        if valid_count >= 2:
            return {"messages": [], "final_answer": None}

    response = runtime.llm_with_tools.invoke(messages)
    return {"messages": [response]}


def tool_exec_node(state: AgentState) -> dict:
    from langchain_core.messages import ToolMessage
    from langgraph.prebuilt import ToolNode

    runtime = _runtime_or_raise()
    tool_node = ToolNode([runtime.qdrant_retriever_tool])
    result = tool_node.invoke({"messages": state["messages"]})

    parsed_products = []
    for m in result["messages"]:
        if isinstance(m, ToolMessage):
            try:
                products = ast.literal_eval(m.content)
                if isinstance(products, list):
                    parsed_products.extend(products)
            except Exception:
                pass

    return {
        "messages": result["messages"],
        "retrieved_products": state.get("retrieved_products", []) + parsed_products,
        "trial_count": state.get("trial_count", 0) + 1,
    }


def should_continue(state: AgentState) -> str:
    from langgraph.graph import END

    runtime = _runtime_or_raise()
    if state.get("trial_count", 0) >= runtime.settings.max_trials:
        return END

    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"

    if state.get("final_answer"):
        return END

    return END


def build_agent_graph():
    from langgraph.graph import END, StateGraph
    from langgraph.graph.message import add_messages

    AgentState.__annotations__["messages"] = Annotated[List[Any], add_messages]
    g = StateGraph(AgentState)
    g.add_node("agent", agent_node)
    g.add_node("tools", tool_exec_node)
    g.set_entry_point("agent")
    g.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    g.add_edge("tools", "agent")
    return g.compile()


def run_agent(user_query: str, constraints: List[str] | None = None, verbose: bool = True) -> Dict:
    from langchain_core.messages import AIMessage

    runtime = _runtime_or_raise()
    initial_state = make_initial_state(user_query, constraints)
    final_state = runtime.agent_graph.invoke(initial_state)

    final_msg = next(
        (m for m in reversed(final_state["messages"]) if isinstance(m, AIMessage) and not getattr(m, "tool_calls", None)),
        None,
    )
    answer = final_msg.content if final_msg else "No answer generated."

    if verbose:
        print(answer)

    return {
        "query": user_query,
        "constraints": constraints or [],
        "answer": answer,
        "trial_count": final_state.get("trial_count", 0),
        "products_fetched": len(final_state.get("retrieved_products", [])),
        "retrieved_products": final_state.get("retrieved_products", []),
    }


class HealthAgentRunner:
    def __init__(self, graph=None, max_trials: int | None = None):
        runtime = _runtime_or_raise()
        self.graph = graph or runtime.agent_graph
        self.max_trials = max_trials or runtime.settings.max_trials

    def run(
        self,
        user_query: str,
        health_constraints: List[str] | None = None,
        verbose: bool = False,
    ) -> Dict[str, Any]:
        from langchain_core.messages import AIMessage

        initial_state = make_initial_state(user_query, health_constraints)
        final_state = self.graph.invoke(initial_state)

        final_msg = next(
            (m for m in reversed(final_state["messages"]) if isinstance(m, AIMessage) and not getattr(m, "tool_calls", None)),
            None,
        )
        answer = final_msg.content if final_msg else "No answer generated."
        success = final_msg is not None and len(final_state.get("retrieved_products", [])) > 0

        result = {
            "query": user_query,
            "constraints": health_constraints or [],
            "answer": answer,
            "trial_count": final_state.get("trial_count", 0),
            "products_fetched": len(final_state.get("retrieved_products", [])),
            "retrieved_products": final_state.get("retrieved_products", []),
            "success": success,
        }

        if verbose:
            print(result["answer"])

        return result

    @staticmethod
    def component_map() -> Dict[str, str]:
        return {
            "agent_node": "Manager Agent   -- query decomposition + planning",
            "tool_exec_node": "Researcher Agent -- retrieval + data accumulation",
            "should_continue": "Analyzer Agent  -- constraint verification + routing",
            "smart_retrieve": "Researcher tool  -- keep as-is, no changes needed",
            "AgentState": "Shared state    -- expand fields when splitting",
        }
