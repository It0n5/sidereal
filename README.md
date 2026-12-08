# sidereal

**Sidereal** is a visual explorer for vector collections, knowledge graphs and agent activity, drawn as a galaxy. Load records with embeddings and relationships, then move through them as a star field, a graph, or a set of pathways. One HTML file, no dependencies, and no network calls unless you connect a data source yourself.

![Sidereal showing its built-in demo: nine collections arranged as a spiral galaxy](docs/screenshot.jpg)

It opens with a built-in demo of 1,450 records, so everything can be tried before you load data of your own. The demo vectors are hashed keyword features, not a semantic embedding model, and the interface says so.

## Features

| Area | What it does |
|---|---|
| **Three views** | Vector field, Graph and Pathways, over the same data |
| **Two renderers** | 2.5D on Canvas 2D, and 3D on native WebGPU with orbit, pan and depth controls. No WebGL and no runtime libraries |
| **Six layouts** | Atlas (your coordinates), Spiral galaxy, Resonance (cosine distance from a chosen record), Graph layers, Time horizon, and Metric field |
| **Search and routes** | Exact cosine search, keyword fallback, neighbourhoods up to six hops, and shortest routes between records |
| **Scenes** | Regions, pinned observations, and progress channels for several agents at once, applied from one validated JSON object |
| **Compare and analyse** | Cosine, shared neighbours, overlap and directed path for two records; graph statistics |
| **Workspaces** | Save in the browser, export workspace JSON, or export a self-contained HTML file with your data inside |
| **Scripting** | `window.sidereal` exposes the full API; commands also arrive by same-origin `postMessage`, an optional `BroadcastChannel`, and WebSocket, SSE or HTTP polling bridges |

Pathways and channels show events that your own system reports. They are not a view of a model's internal reasoning.

## Run it

Download `index.html` and open it in a browser. To host it, turn on GitHub Pages for this repository (Settings → Pages → deploy from the `main` branch).

If a browser restricts WebGPU or saved workspaces for pages opened from disk, use the optional launcher, which serves the folder on `127.0.0.1` only:

```
python3 serve.py
```

The 3D view needs a browser and device with WebGPU. Without it, Sidereal reports why and stays in 2.5D. Use a desktop browser; the interface is designed for a wide screen.

## Load your own data

Open **Connect data → Import / export → Choose JSON file**, or call the API from the browser console:

```js
sidereal.load({
  name: 'My knowledge graph',
  collections: [{ id: 'notes', name: 'Notes', color: '#86cddc' }],
  nodes: [
    { id: 'a', label: 'Memory', collection: 'notes', type: 'document',
      x: -200, y: 0, embedding: [0.1, 0.8, 0.2], text: 'Source text' },
    { id: 'b', label: 'Reasoning', collection: 'notes', type: 'concept',
      x: 200, y: 0, embedding: [0.2, 0.7, 0.3] }
  ],
  edges: [{ id: 'ab', source: 'a', target: 'b', label: 'informs', weight: 0.8, directed: true }]
});
```

Sidereal does not run a dimensionality reduction. Supply `x` and `y` (and optionally `z`) from UMAP, PCA or a graph layout if position should mean something; otherwise records are placed by collection.

### Try the samples

`examples/sample-graph.json` is a 19-record graph, and `examples/sample-scene.json` is a scene that uses its record IDs.

1. Import `sample-graph.json` as above.
2. Open **Studio → Direct → Open scene director**, paste the contents of `sample-scene.json`, then **Validate** and **Apply scene**.

![The sample graph with the sample scene applied: two regions, two observations and two progress channels](docs/sample-scene.jpg)

## Documentation

[docs/INTEGRATION.md](docs/INTEGRATION.md) is the full integration guide: the data contract, scenes, the 3D view, the command envelope, bridge transports, embedding in another page, limits, and controls. The same guide can be downloaded from **Connect data** inside the app.

## Keyboard

| Key | Action |
|---|---|
| `3` | Switch between 2.5D and 3D |
| `F` | Fit everything in view |
| `/` | Search |
| `P` | Projection studio |
| `L` or Shift-drag | Box selection |
| `Space` | Pause |
| `I` | Expand the map |
| `Esc` | Close panels |

## Privacy

Data you load stays in the browser. Nothing is fetched or sent unless you connect a bridge or supply an adapter. Keep database credentials and model API keys in your own backend, not in the page.

## License

[MIT](LICENSE)
