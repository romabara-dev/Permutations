PNG_BASE_DIR = r"C:\Users\roman\OneDrive\Documents\Claude cowork\Coderbyte\No Empty Swap"


def BinaryTreePermutation(arr):
    import re

    MISSING = -1

    def parse_input(raw):
        """Accept a list or a string like '[3, 7, -1]' / '3 7 -1'; return list of ints."""
        if isinstance(raw, (list, tuple)):
            return list(raw)
        return [int(tok) for tok in re.findall(r"-?\d+", str(raw))]

    def is_valid_representation(values):
        """Non-empty, values >= -1, real root, no node below a missing parent."""
        if not values or any(v < MISSING for v in values) or values[0] == MISSING:
            return False
        return all(values[(i - 1) // 2] != MISSING
                   for i in range(1, len(values)) if values[i] != MISSING)

    def build_tree(values, i=0):
        """Heap layout: children of index i are 2i+1 and 2i+2; -1 / out of range = missing.
        A node is stored as a tuple (value, left, right); a missing node is None."""
        if i >= len(values) or values[i] == MISSING:
            return None
        return (values[i], build_tree(values, 2 * i + 1), build_tree(values, 2 * i + 2))

    def rightmost_sums(node):
        """Rightmost-path sum for every permutation (child swaps) of the subtree."""
        if node is None:
            return [0]
        value, left_node, right_node = node
        if left_node is None and right_node is None:
            return [value]
        left, right = rightmost_sums(left_node), rightmost_sums(right_node)
        not_swapped = [value + r for _ in left for r in right]
        if left_node is None or right_node is None:
            return not_swapped          # only one child: nothing to swap
        swapped = [value + l for l in left for _ in right]
        return not_swapped + swapped

    def all_trees(node):
        """Every permutation (child swaps) of the subtree, as a list of trees."""
        if node is None:
            return [None]
        value, left_node, right_node = node
        if left_node is None and right_node is None:
            return [node]
        lefts, rights = all_trees(left_node), all_trees(right_node)
        not_swapped = [(value, l, r) for l in lefts for r in rights]
        if left_node is None or right_node is None:
            return not_swapped          # only one child: nothing to swap
        swapped = [(value, r, l) for l in lefts for r in rights]
        return not_swapped + swapped

    def save_pngs(trees, base_dir):
        """Draw each tree and save it as a PNG in a new run folder; the rightmost path is green."""
        import os
        from datetime import datetime
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        # new folder per run, e.g. Permutations_2026-12-06_14-30-05 (numbered if it already exists)
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        out_dir, suffix = os.path.join(base_dir, "Permutations_" + stamp), 1
        while os.path.exists(out_dir):
            suffix += 1
            out_dir = os.path.join(base_dir, "Permutations_%s_%d" % (stamp, suffix))
        os.makedirs(out_dir)
        for number, tree in enumerate(trees, 1):
            nodes, edges, counter = [], [], [0]   # nodes: [x, y, value, on_rightmost_path]

            def place(node, depth, green):
                if node is None:
                    return None
                value, left_node, right_node = node
                left_idx = place(left_node, depth + 1, False)
                idx = len(nodes)
                nodes.append([counter[0], -depth, value, green])
                counter[0] += 1
                right_idx = place(right_node, depth + 1, green)
                edges.extend((idx, c) for c in (left_idx, right_idx) if c is not None)
                return idx

            place(tree, 0, True)
            total = sum(n[2] for n in nodes if n[3])

            fig, ax = plt.subplots(figsize=(1 + 0.9 * len(nodes), 1.5 + 0.9 * (-min(n[1] for n in nodes))))
            for a, b in edges:
                on_path = nodes[a][3] and nodes[b][3]
                ax.plot([nodes[a][0], nodes[b][0]], [nodes[a][1], nodes[b][1]],
                        color="green" if on_path else "black", lw=2 if on_path else 1, zorder=1)
            for x, y, value, green in nodes:
                ax.text(x, y, str(value), ha="center", va="center", zorder=2, fontsize=12,
                        color="green" if green else "black",
                        bbox=dict(boxstyle="circle,pad=0.5", fc="white",
                                  ec="green" if green else "black", lw=2 if green else 1))
            ax.set_title("Permutation %d  (rightmost sum = %d)" % (number, total))
            ax.set_xlim(-1, len(nodes))
            ax.set_ylim(min(n[1] for n in nodes) - 0.7, 0.7)
            ax.axis("off")
            fig.savefig(os.path.join(out_dir, "permutation_%02d_sum_%d.png" % (number, total)),
                        dpi=120, bbox_inches="tight")
            plt.close(fig)

    arr = parse_input(arr)
    if not is_valid_representation(arr):
        arr = "invalid"
    else:
        tree = build_tree(arr)
        sums = sorted(rightmost_sums(tree))
        arr = "[" + ",".join(map(str, sums)) + "]"
        try:   # saving images is optional: skip silently if matplotlib/folder is unavailable
            save_pngs(all_trees(tree), PNG_BASE_DIR)
        except Exception:
            pass

    return arr

# keep this function call here 
print(BinaryTreePermutation(input()))