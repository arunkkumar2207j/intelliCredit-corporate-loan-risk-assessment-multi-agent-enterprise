from .graphs.workflow import loan_graph

def save_graph_viz():
    try:
        # This creates a PNG of your agents and their connections
        img_data = loan_graph.get_graph().draw_mermaid_png()
        with open("workflow_map.png", "wb") as f:
            f.write(img_data)
        print("✅ Graph visualization saved to workflow_map.png")
    except Exception as e:
        print(f"Could not generate image: {e}")
        print(loan_graph.get_graph().print_ascii())

if __name__ == "__main__":
    save_graph_viz()