# Sidereal 4 · integration guide

Sidereal is a dependency-free HTML/JavaScript projection surface. Open index.html directly in a modern browser. All artwork and application code are embedded. No network call happens until you connect a bridge or supply an adapter.

## Native WebGPU view (v4)

The header's **2.5D / 3D** switch changes renderers while retaining the graph and scene. `setMode('vector' | 'graph' | 'pathways')` still controls relationship display, and `project()` still selects the spatial projection. The new dimension is independent of both.

```js
const result = await sidereal.setRenderer('3d');
if (result.backend !== 'webgpu') console.log(result.reason);
await sidereal.setRenderer('2.5d');

sidereal.set3D({ depthMode: 'auto', depthScale: 1.25, autoRotate: false });
sidereal.set3D({ depthMode: 'supplied' });
sidereal.set3D({ depthMode: 'activation' });
sidereal.set3D({ depthMode: 'field', depthField: 'metadata.confidence' });
sidereal.setCamera3D({ yaw: 0.28, pitch: 0.48, distance: 5000,
  target: [0, 0, 0] }, { animate: true });

await sidereal.applyRendererView({
  dimension: '3d',
  settings: { depthMode: 'field', depthField: 'metadata.confidence', depthScale: 1 },
  camera: { yaw: 0.3, pitch: 0.5, distance: 4500, target: [0, 0, 0] }
});
console.log(sidereal.getRenderer());
console.log(sidereal.getProjection3D());
console.log(sidereal.getRendererSchema());
```

`applyRendererView` validates every supplied setting and camera field before changing either. Invalid configuration rejects the promise without changing the view. Hardware failure is different: valid settings are retained, the returned backend is `canvas2d`, and `reason` explains why 3D could not start. `setRenderer` is asynchronous and returns actual status; do not infer success from requesting it. It initializes the GPU only when requested and reuses it across toggles. A lost device switches back to 2.5D; selecting 3D again requests a replacement. `dispose()` releases GPU resources.

### Coordinates and depth

Nodes accept optional finite `z` coordinates from -1,000,000 to 1,000,000. Source `x`, `y`, and `z` remain intact in graph snapshots and patches. `getProjection3D()` returns destination `{id,x,y,z,depthSource}` values for the current layout, including during a layout transition. X/Y use the existing screen-oriented convention: increasing Y points down. The camera uses Cartesian coordinates `[x, -projectedY, z]`, with Y up and positive Z facing the front camera. Camera angles are radians, pitch is -1.54..1.54, distance is 25..100,000,000, and each target component is within ±10,000,000.

| Depth mode | Z in the rendered volume |
| --- | --- |
| `auto` | Supplied `z` when present; otherwise stable illustrative layers based on record and collection IDs |
| `supplied` | Supplied `z`, or zero if absent |
| `activation` | `(activation - 0.5) * 1200` |
| `field` | Numeric field normalized to -700..700; constant/missing values are at zero |

`depthScale` multiplies those values and accepts 0..3. A value of zero flattens the field while retaining the perspective camera. Field paths accept activation, size, degree, x, y, z, and nested metadata fields. Numeric values update after graph patches or signals. Illustrative depth is not an inferred embedding dimension, statistical reduction, or model state.

All six spatial projections work in 3D. Regions become wireframe bounding boxes around their member positions; annotations follow their referenced nodes or `{x,y,z?}` coordinates. The XY overview remains an XY overview and marks the orbit target. Mouse selection chooses the nearest ray/sphere intersection, with a small screen-space target for tiny records. Box selection selects projected centers, including overlapping records. Node labels and annotation cards are an overlay for readability. Solid event segments correspond to an available directed/undirected graph link; dashed segments indicate event sequence only.

### AI and persistence

New commands: `{op:'renderer',dimension:'3d'}`, `{op:'renderer'}` to read status, `{op:'volume',data:settings}`, `{op:'camera3d',data:camera}`, `{op:'projection3d'}`, and `{op:'rendererView',data:{dimension,settings,camera}}`. Same-origin command transports already await asynchronous results. Existing scene/projection/stream messages work in either renderer. A `renderer` event reports state changes. `getTelemetry()` includes the current renderer and camera/depth settings.

The optional WebMCP tool `sidereal_set_renderer` accepts the object described by `getRendererSchema()`. `sidereal_read_state` includes renderer status. The seven WebMCP tools are available only in browsers that support registration; the ordinary JavaScript API always exists.

Workspace JSON (format version 3 with optional `view.volume`) and portable HTML retain both camera states, requested dimension, and volume settings. Restoring a 3D workspace attempts WebGPU initialization and falls back to 2.5D when unsupported. The graph, filters, selection, annotations, and streams survive that fallback. Legacy workspaces without `view.volume` open in 2.5D.

### Fully local operation

Shaders, artwork, and renderer code are embedded. No external code, font, CDN, API, or asset is fetched. WebGPU depends on browser/device support and an origin the browser considers secure. Local-file support varies by browser. The optional `serve.py` launcher in the repository binds only to 127.0.0.1, selects a free port, serves this HTML, and opens the browser. It does not connect to any database or model.

## Projection studio and AI scenes (v3)

Open **Studio**, or press **P**. These spatial layouts are independent of the Vector field / Graph / Pathways display modes. Layout changes animate between coordinates and preserve the original node `x` / `y` values in graph snapshots.

| Layout | API type | Position means |
| --- | --- | --- |
| Atlas | `supplied` | Original supplied coordinates, or the deterministic collection coordinates assigned during import |
| Spiral galaxy | `spiral` | Collections arranged into spiral arms; illustrative geometry |
| Resonance | `similarity` | Cosine distance from a chosen embedding; angle groups collections |
| Graph layers | `hierarchy` | Shortest outgoing graph-hop depth from an anchor; undirected links work both ways |
| Time horizon | `timeline` | Timestamp on X, collection on Y |
| Metric field | `scatter` | Your numeric X and Y fields; larger Y values appear higher |

```js
sidereal.project({ type: 'spiral' });
sidereal.project({ type: 'similarity', anchor: 'a' });
sidereal.project({ type: 'hierarchy', anchor: 'a', maxDepth: 8 });
sidereal.project({ type: 'timeline', field: 'metadata.createdAt' });
sidereal.project({ type: 'scatter', xField: 'metadata.confidence', yField: 'degree' });
sidereal.project({ type: 'supplied' }, { fit: true, animate: false });
const projectedCoordinates = sidereal.getProjection(); // [{ id, x, y, metric? }]
```

`project()` returns a concise projection summary. `getProjection()` returns destination coordinates, including during a transition; `getState()` retains the graph's source coordinates. Layouts recalculate when records change. A deleted anchor, or a layout whose required data disappears, falls back to Atlas.

Resonance uses radius `95 + (1 - cosine) * 650` world units; the anchor is at the center. Records without embeddings occupy a separate outer ring. Angles are illustrative. Zero vectors have cosine 0. Graph layers are breadth-first graph depth, not inferred causality. Unreached records occupy a final layer. Maximum depth is an integer from 1 to 30.

Numeric fields accept `activation`, `size`, `degree`, source `x` / `y` / `z`, and nested fields such as `metadata.metrics.confidence`. Dates accept ISO timestamps or epoch milliseconds. Use timestamps with an explicit UTC offset; the demo uses UTC. Missing fields are shown in an unplaced lane. If no records have valid values for a requested timeline/scatter layout, the command fails without changing the view.

### Direct a scene with one validated object

```js
sidereal.applyScene({
  version: 1,
  projection: { type: 'similarity', anchor: 'a' },
  encoding: { size: 'degree', color: 'collection' },
  atmosphere: { theme: 'aurora', bloom: 0.9, densityClouds: true },
  regions: [{ id: 'evidence', label: 'Supporting evidence',
    nodeIds: ['a', 'b'], color: '#86cddc', description: 'Retrieved context' }],
  annotations: [{ id: 'finding-1', nodeId: 'b', title: 'Evidence found',
    text: 'An observation supplied by your application.', kind: 'discovery' }],
  streams: [{ id: 'retriever', label: 'Retriever', color: '#bca9e5',
    steps: ['a', 'b'], progress: 0.6, status: 'active', source: 'reported' }],
  selection: ['a', 'b']
});
```

All referenced IDs must already exist. Validation completes before any part of the scene changes. Omitted top-level sections remain unchanged. `encoding` and `atmosphere` merge their supplied fields; array sections replace their previous arrays. Use an empty array to clear a section. `applyScene(spec, { fit: false, animate: false })` controls camera fit and layout interpolation. Camera fit defaults to true when `projection` is supplied.

`encoding.size` accepts `original`, `degree`, or `activation`. `encoding.color` accepts `collection`, `activation`, or `type`. Landmarks retain their recognizable shapes. Atmosphere themes are `aurora`, `ember`, and `abyss`; bloom is 0–1.5. Additional atmosphere booleans are `densityClouds`, `contours`, `annotations`, and `regions`. Density clouds show where visible records gather; they are an illustrative binned display, not a statistical density estimate.

Regions are convex outlines of referenced records. An annotation either follows a `nodeId` through every projection or stays at a supplied `{ x, y }` in projected world space. Annotation kinds are `note`, `discovery`, and `warning`. User text is displayed as text, never executed.

**Scene director** lets you paste, validate, apply, and export scene JSON. `examples/sample-scene.json` in the repository uses the IDs in `examples/sample-graph.json`. Import the graph first, then paste the scene into Studio → Direct → Open scene director.

```js
const scene = sidereal.getScene();
const checked = sidereal.validateScene(spec); // Validate without applying.
const schema = sidereal.getSceneSchema();     // JSON Schema for structured output.
sidereal.clearSceneLayers(); // Clears regions, observations, channels and multi-selection.
```

Pass the scene schema to your own model's structured-output system, then pass its parsed JSON to `applyScene`. This page does not make model requests by itself. Graph snapshots and scene specifications have separate contracts. Do not pass a graph snapshot to `applyScene`.

### Concurrent agent channels

Channels display reported progress independently of the single pathway player. Connect retrieval, evaluator, planner, or tool events to separate stream IDs:

```js
sidereal.upsertStream({ id: 'agent-1', label: 'Retriever',
  steps: ['a', 'b'], progress: 0.2, status: 'active', source: 'reported' });
sidereal.upsertStream({ id: 'agent-1', progress: 0.8 }); // Other fields retained.
sidereal.upsertStream({ id: 'agent-1', progress: 1, status: 'complete' });
sidereal.removeStream('agent-1');
sidereal.setStreams([]); // Replace the entire channel list.
```

Progress is normalized 0–1 across the supplied steps. Repeated record IDs are supported. Status is `queued`, `active`, `complete`, or `error`. Solid links have a suitable graph edge; dashed links connect consecutive reported events without that edge. Channels marked `reported` advance only when your system reports progress. Their visual halos can animate with Motion enabled. Clicking a channel opens its event list and can turn it into an inspectable pathway.

**Ignite the field** explicitly starts three looping demo channels with regions and observations on the demo graph. They are labeled demo, and no model is running. On imported data this button instead simulates a spread through outgoing graph connections. Saved demo channel positions restore as static scene state until you explicitly start the demo again.

### Select, compare, annotate, and explore

Hold **Shift** while dragging a rectangle, or use **L / Box selection**. Ctrl/Command adds to an existing box selection. Shift-click toggles one record. The selection bar can focus the records, compare the first two, make a region, or export a graph subset. Record inspector actions provide a keyboard-accessible way to add records to the selection and pin observations.

```js
sidereal.setSelection(['a', 'b']);
const evidence = sidereal.compareRecords('a', 'b');
// cosine, sharedNeighbors, neighborhoodJaccard, directedPath, connections
sidereal.annotate({ id: 'note-1', nodeId: 'b', title: 'Review this source',
  text: 'Why this record matters.', kind: 'note' });
sidereal.annotate({ id: 'note-1', text: 'Updated observation' });
sidereal.removeAnnotation('note-1');
const stats = sidereal.analyzeGraph();
const wave = sidereal.propagate({ from: 'a', hops: 3, decay: 0.65, duration: 4200 });
// { simulated: true, nodes: [{ id, depth, strength }] }
```

Comparison computes exact cosine where both vectors exist, shared neighbors, neighborhood Jaccard overlap, and a shortest directed path up to 128 hops. These are separate measurements, not an AI verdict. Graph statistics include embedding coverage, isolated nodes, mean activation, and the ten records with the most incident connections.

Simulated spread respects edge direction, supports 1–6 hops, and visits at most 1,500 records per wave. It changes the visualization without changing reported node activation. At most six waves are retained. Double-click a record to start one. Use `signal()` to update actual reported activation values. Pausing or disabling Motion freezes temporal effects.

Atmosphere also offers a collection tour and **Save map as PNG**. The PNG captures the rendered canvas at its current camera position, excluding interface panels. Dragging, zooming, focusing a record, or pressing Escape stops the tour.

### Scene persistence, messages, and bounds

Workspace format version 3 stores the scene alongside graph data, camera, filters, pathways, and bookmarks. Version 2 workspaces remain importable. Removing records prunes their selection, annotations, region memberships, and any channel that references them. Saved scenes remain portable in both workspace JSON and exported HTML. Transient spread animations and an active camera tour are not restored.

New bridge messages use the existing sequence rules:

```json
{ "type": "scene", "sequence": 10, "data": { "projection": { "type": "spiral" } } }
{ "type": "stream", "sequence": 11, "data": { "id": "retriever", "steps": ["a", "b"], "progress": 0.5 } }
{ "type": "projection", "sequence": 12, "data": { "type": "hierarchy", "anchor": "a" } }
```

New `command()` operations: `scene`, `project`, `streams`, `stream`, `annotate`, `selection`, and `propagate` take `data`; `scene` and `project` accept optional `options`. `removeStream` and `removeAnnotation` take `id`. `compare` takes `a` and `b`. `readScene`, `projection`, `analyze`, and `clearScene` need only `op`. `scene` / `stream` / `selection` / `projection` / `propagation` events are available through `on()` and the existing DOM event aliases.

Scene limits: 64 regions, at most 2,000 members each and 10,000 total memberships; 64 annotations; 24 streams with 1–200 steps each; 2,000 selected records. Titles/labels support up to 160 characters and descriptions up to 2,000. The Scene director editor accepts up to 2 MB. Rendering samples long channel sets after a total budget of 1,800 segments; all events remain available in scene exports.

When a compatible browser exposes `document.modelContext.registerTool`, Sidereal registers seven optional tools: `sidereal_read_state`, `sidereal_focus_node`, `sidereal_search`, `sidereal_read_scene`, `sidereal_apply_scene`, `sidereal_analyze_graph`, and `sidereal_set_renderer`. This is progressive enhancement. Direct `window.sidereal` calls and the local UI work without that browser capability.


## Data contract

Use window.sidereal (window.spatial is the same object).

~~~js
sidereal.load({
  name: 'My knowledge graph',
  collections: [{ id: 'notes', name: 'Notes', color: '#86cddc' }],
  nodes: [
    { id: 'a', label: 'Memory', collection: 'notes', type: 'document',
      x: -200, y: 0, embedding: [0.1, 0.8, 0.2], text: 'Source text',
      metadata: { source: 'notes.md' } },
    { id: 'b', label: 'Reasoning', collection: 'notes', type: 'neuron',
      x: 200, y: 0, embedding: [0.2, 0.7, 0.3] }
  ],
  edges: [{ id: 'ab', source: 'a', target: 'b', label: 'informs',
            weight: 0.8, directed: true }]
});
~~~

IDs are stable strings. Node types: document, concept, neuron, planet, hub, blackhole. Embeddings must have the same dimension. x and y must be supplied together. Without coordinates a deterministic collection layout is generated. Supply UMAP/PCA/graph-layout coordinates from your backend for meaningful spatial relationships. The browser does not run a dimensionality reduction algorithm.

## Search and observable pathways

~~~js
const matches = sidereal.query({ vector: [0.1, 0.8, 0.2], k: 5,
  filter: { collection: 'notes' } });
// Return values: [{ id, score }], exact cosine, descending.
sidereal.setAdapter({
  search: async text => {
    const r = await fetch('http://localhost:8787/search', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text })
    });
    if (!r.ok) throw new Error('Search failed: ' + r.status);
    return r.json(); // [{ id: 'a', score: 0.95 }]; IDs must already be loaded.
  }
});
// Alternative: setAdapter({ embed: async text => [numeric, vector] }).
sidereal.trace({ id: 'run-1', source: 'my-agent', title: 'Evidence retrieval',
  duration: 8000, steps: [
    { nodeId: 'a', label: 'Retrieved', score: 0.95 },
    { nodeId: 'b', label: 'Activated', detail: 'Reported tool event' }
  ] });
sidereal.signal({ nodeId: 'b', activation: 0.9 });
~~~

Text search uses the adapter when configured. An embed adapter enables local exact cosine. Imported data without an adapter falls back to keyword overlap. Demo data uses 64-dimensional hashed keyword features; it is not a semantic embedding model. Zero vectors have similarity 0. External pathways display reported events, not a model’s hidden chain of thought or actual neural internals. Directed edges constrain automatic graph routes. Dashed trace links indicate consecutive events without an appropriate graph edge.

## Mutations, events, control

~~~js
sidereal.upsert({ nodes: [{ id: 'a', text: 'Updated source' }] });
sidereal.remove({ nodeIds: ['a'], edgeIds: [] });
sidereal.command({ op: 'signal', data: { nodeId: 'b', activation: 0.7 } });
sidereal.focus('b');
sidereal.setMode('graph'); // vector | graph | pathways
sidereal.setPaused(true);
sidereal.step();
const snapshot = sidereal.getState();
const schema = sidereal.getSchema();
const unsubscribe = sidereal.on('select', ({ node }) => console.log(node.id));
unsubscribe();
~~~

All graph replacements and mutations are validated before committing. Removing a node also removes incident edges. Upserts merge fields by stable ID; edge upserts require IDs. Graph deltas retain the camera. Supported events: data, select, search, trace, traceStep, signal, view, filter, bookmark, workspace, connection, error. Events also dispatch as DOM CustomEvents named sidereal:EVENT and spatial:EVENT. Async adapter responses are ignored after the dataset changes or a newer search starts.

## Local workspaces and portable HTML

Open **Workspace** to save a named universe in this browser, restore it, or download a self-contained HTML file with the current dataset. **Export this universe as HTML** embeds the data, all graphics, code, and view state. You can open that file directly without a server. Export workspace JSON when you want a smaller state file to open in any copy of Sidereal.

A workspace contains the graph, camera, selection, collection, filters, bookmarks, layers, query text, playback settings, active trace, and the last 20 pathways. Adapter functions and live connections are not saved. The event journal is session-only and has its own JSON export. Saves are explicit; opening Sidereal does not automatically overwrite or restore a browser workspace.

~~~js
const portableState = sidereal.getWorkspace();
sidereal.loadWorkspace(portableState); // Validates graph and view before changing either.
const saved = await sidereal.saveWorkspace('Research atlas');
console.log(await sidereal.listWorkspaces());
await sidereal.openWorkspace(saved.id);
sidereal.bookmark('b', true);
console.log(sidereal.getBookmarks());
sidereal.exportHTML(); // Initiates a browser download and leaves a Save link.
// await sidereal.deleteWorkspace(saved.id); // Irreversible browser-local removal.
~~~

Saving the same open workspace name updates it. A different name creates a separate save. IndexedDB storage belongs to this browser and origin; availability for file:// pages and renamed/moved HTML files varies by browser. Portable HTML and workspace JSON are the reliable way to move a universe between computers. Neither browser-local saves nor downloaded exports require network access. If an automatic download is blocked, use the visible Save link that appears after export.

## Graph lenses and routes

~~~js
sidereal.setFilter({ collections: ['notes'], types: ['neuron'],
  minActivation: 0.4, minWeight: 0.5 });
sidereal.setFilter({}); // Reset; filters never delete graph records.
const neighborhood = sidereal.getNeighbors('a', { hops: 2, direction: 'out' });
sidereal.isolate('a', { hops: 1, direction: 'any' });
const path = sidereal.findPath({ from: 'a', to: 'b', direction: 'out', maxHops: 24 });
// { nodeIds, edgeIds, hops }; no route returns empty arrays and hops: null.
sidereal.route({ from: 'a', to: 'b', direction: 'out', maxHops: 24 });
// Same result, plus a pathway visualization and camera fit.
sidereal.setImmersive(true);
~~~

Filters accept types, collections, minimum activation, minimum edge weight, and an optional IDs array (`ids`). They replace the previous filter. All supplied conditions must match. Neighbor exploration supports one to six hops and `out`, `in`, or `any` direction. Routes use breadth-first search for the fewest edges, not a weighted-cost path. Route direction supports `out` or `any`, and maxHops supports 1–128. Undirected edges are traversable either way. Filters affect display; query() continues to use its own explicit filter, and route finding searches the full loaded graph. Searching or plotting a route clears display filters so results are visible.

Use **Filter the universe** for record and relationship thresholds, activation colors, and relationship labels. Use a record inspector's **Neighborhood**, **Route from here**, **Route to here**, and **Bookmark** actions. The route dialog accepts record IDs or a unique exact label.

## Playback and live updates

~~~js
sidereal.trace({ id: 'run-1', title: 'A live retrieval', source: 'my-agent',
  duration: 8000, steps: [{ nodeId: 'a', label: 'Retrieved' }] });
sidereal.appendTrace({ id: 'run-1', steps: [{ nodeId: 'b', label: 'Activated' }] });
sidereal.seekTrace({ index: 1 }); // Zero-based. Seeks pause playback.
sidereal.seekTrace({ progress: 0.5 }); // Normalized 0..1.
sidereal.setPaused(false);
console.log(sidereal.getTraceHistory());
console.log(sidereal.getJournal());
sidereal.applyPatch({
  removeNodeIds: [], removeEdgeIds: [],
  nodes: [{ id: 'b', activation: 0.75 }],
  edges: [{ id: 'ab', weight: 0.92 }]
});
~~~

The timeline offers scrubbing, previous/next steps, looping, camera follow, and inspecting the active record. **Pathways and activity** shows recent paths with replay and a bounded event journal. These controls describe supplied events, not a claim about model internals.

appendTrace requires the current trace ID and validates all steps before extending the path. It preserves the traveled step position, extends duration by 1.2 seconds per new step up to one hour, and retains the current paused setting. A trace has at most 500 steps. applyPatch performs deletions and merges in one validated transaction; removing a node also removes its incident edges. Retained nodes and edges keep fields omitted from a patch. Invalid patches leave the current graph unchanged. Selected records, bookmarks, neighborhoods, and saved paths are pruned when their records disappear.

## Command envelope

Use `sidereal.command({ op, ... })` directly, through same-origin postMessage, or through the optional BroadcastChannel. Command operations include `load`, `upsert`, `remove`, `patch`, `trace`, `appendTrace`, `signal`, `query`, `filter`, `route`, `seek`, `loadWorkspace` (all take `data`); `neighbors` takes `id` and `options`; `focus` takes `id`; `search` takes `text`; `view` takes `mode`; `pause` takes `paused`; `state`, `workspace`, and `clearTrace` need only `op`. Browser-local storage and HTML export are explicit direct API/UI operations, not bridge commands.

## Bridge transports

~~~js
sidereal.connect({ url: 'ws://localhost:8787', transport: 'websocket' });
sidereal.connect({ url: 'http://localhost:8787/events', transport: 'sse' });
sidereal.connect({ url: 'http://localhost:8787/state', transport: 'http', interval: 3000 });
sidereal.disconnect();
~~~

Send JSON objects with type, data, and an optional sequence. WebSocket and SSE deliver one JSON object per message. HTTP returns one message or the snapshot itself. SSE uses ordinary data: lines.

~~~json
{ "type": "snapshot", "sequence": 1, "data": { "nodes": [], "edges": [] } }
{ "type": "delta", "sequence": 2, "data": { "nodes": [], "edges": [], "removeNodeIds": [], "removeEdgeIds": [] } }
{ "type": "trace", "data": { "steps": [{ "nodeId": "b" }] } }
{ "type": "signal", "data": { "nodeId": "b", "activation": 0.9 } }
{ "type": "traceAppend", "data": { "id": "run-1", "steps": [{ "nodeId": "b" }] } }
~~~

Send an initial snapshot to replace demo data before sending deltas. A bridge snapshot is always marked external. Sequence numbers are global per connection, strictly increasing, and optional; stale numbers are ignored. Numbers are committed only after validation succeeds. Reconnection uses capped exponential backoff. Sequence tracking persists across reconnect attempts and resets on an explicit new connection; maintain your sequence across reconnects, or omit sequence if the server restarts it. UI reports stale data after 30 seconds or three poll intervals, whichever is longer. Invalid messages leave existing data intact.

Keep database credentials and model API keys in a backend bridge. Configure CORS for the serving origin; a file:// page has a null origin. Hosted HTTPS pages may block insecure local endpoints; use the downloaded HTML or an HTTPS/WSS bridge. sidereal does not bypass browser mixed-content or private-network restrictions. No HTTP endpoints are served by the standalone file.

## Embedding in another interface

Same-origin postMessage is supported for hosted pages:

~~~js
iframe.contentWindow.postMessage({ channel: 'sidereal', type: 'command',
  id: 'request-1', command: { op: 'focus', id: 'b' } }, location.origin);
// Reply: { channel: 'sidereal', type: 'result', id, result } or { ..., error }
~~~

Messages from opaque file:// origins are intentionally not accepted. Direct JavaScript APIs work in the standalone file. Enable an optional same-origin BroadcastChannel with sidereal.openChannel('sidereal-v1'); send { type: 'command', id, command } and receive { type: 'result', id, result } or error. Channels are not opened automatically. sidereal.dispose() closes connections, channels, and listeners and stops rendering.

## Limits and performance

The 2.5D view uses Canvas 2D. The optional 3D view uses native WebGPU and the same graph limits. No WebGL or runtime libraries are used. WebGPU uses instanced spheres, depth-tested lines and billboards, and four-sample antialiasing. GPU hardware, viewport size, and graph density affect performance; validation limits are not frame-rate guarantees. Up to 20,000 nodes, 80,000 edges, 4,096 vector dimensions, and 4 million total embedding values per view. These are validation limits, not frame-rate guarantees. Large graphs should be windowed on the backend. Rendering samples up to 9,000 graph-mode edges, 2,200 vector-mode edges, or 1,100 pathway-mode edges; all remain queryable and in exports. Vector queries are exact O(nodes × dimensions) on the main thread. For large collections, search in your vector database and return loaded record IDs. Graph JSON imports are limited to 20 MB; workspace JSON imports to 80 MB. The recent pathway history keeps 20 pathways, and the event journal keeps 150 events. Local storage allows up to 20 workspaces, subject to browser storage quotas. Reduced-motion preferences disable animated playback initially; use Step or enable Motion in Layers.

## Controls

In 2.5D, drag / arrows pan. In 3D, drag orbits and right-drag / Alt-drag / arrows pan. Scroll / pinch / +/- zoom. Key 3 switches dimensions. F: fit all. /: search. Space: pause. I: expand/restore map. Escape: close panels. Collections and the record index offer keyboard-accessible alternatives to the canvas. Graph snapshot export includes coordinates, embeddings, relationships, and metadata. Workspace JSON and portable HTML additionally include view state and pathways.
