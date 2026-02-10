# Simulation Engine Documentation

## Overview

The Simulation Engine is a component of the Uka Engine that provides a WebSocket-based real-time simulation system integrated with Ollama for AI-powered business simulations. It uses Bun's native WebSocket implementation and Hono for high-performance, low-latency communication between clients and the AI model.

## Architecture

### Core Components

```
simulation/
├── domain/
│   ├── interfaces/
│   │   ├── ILLMAdapter.ts         # Interface for LLM implementations
│   │   ├── IWebSocketHandler.ts   # Interface for WebSocket handlers
│   │   └── ICacheAdapter.ts       # Interface for caching implementations
│   ├── models/
│   │   ├── SimulationRequest.ts   # Request model for simulation inputs
│   │   └── SimulationResponse.ts  # Response model for simulation outputs
│   └── validators/
│       └── simulation.ts          # Zod validators for simulation data
├── adapters/
│   └── ollama/
│       └── OllamaAdapter.ts       # Ollama implementation of ILLMAdapter
├── services/
│   ├── cache/
│   │   └── RedisCache.ts         # Redis caching implementation
│   ├── SimulationEngine.ts       # Core simulation orchestration service
│   └── WebSocketServer.ts        # Bun WebSocket server implementation
├── routes/
│   └── simulation.routes.ts      # Hono route definitions
└── config/
    └── simulation.config.ts      # Configuration for models and WebSocket
```

### Core Interfaces

#### IWebSocketHandler

```typescript
interface WebSocketData {
  sessionId: string;
  userId: string;
  simulationId: string;
}

interface IWebSocketHandler {
  onConnection(ws: ServerWebSocket<WebSocketData>): void;
  onMessage(ws: ServerWebSocket<WebSocketData>, message: string | Buffer): void;
  onClose(ws: ServerWebSocket<WebSocketData>): void;
  onError(ws: ServerWebSocket<WebSocketData>, error: Error): void;
}
```

#### ILLMAdapter

```typescript
interface ILLMAdapter {
  chat(request: SimulationRequest): Promise<SimulationResponse>;
  streamChat(ws: ServerWebSocket<WebSocketData>, request: SimulationRequest): Promise<void>;
}
```

#### ICacheAdapter

```typescript
interface ICacheAdapter {
  get(key: string): Promise<string | null>;
  set(key: string, value: string, ttl?: number): Promise<void>;
  delete(key: string): Promise<void>;
}
```

## Implementation Details

### WebSocket Server Implementation

```typescript
import { Hono } from 'hono';
import { serve } from 'bun';

class WebSocketServer implements IWebSocketHandler {
  constructor(
    private simulationEngine: SimulationEngine,
    private app: Hono
  ) {
    this.setupWebSocketRoute();
  }

  private setupWebSocketRoute() {
    this.app.get('/simulation', (c) => {
      const upgrade = c.upgrade();
      if (!upgrade) return c.json({ error: 'Upgrade failed' }, 400);

      const userId = c.get('userId');
      const sessionId = crypto.randomUUID();

      upgrade.websocket.data = {
        sessionId,
        userId,
        simulationId: crypto.randomUUID()
      };

### Redis Caching

The RedisCache service provides caching for LLM and transformer results:

```typescript
import { createClient } from 'redis';

class RedisCache implements ICacheAdapter {
  private client;

  constructor() {
    this.client = createClient({
      url: process.env.REDIS_URL
    });
  }

  async get(key: string): Promise<string | null> {
    return await this.client.get(key);
  }

  async set(key: string, value: string, ttl?: number): Promise<void> {
    if (ttl) {
      await this.client.setEx(key, ttl, value);
    } else {
      await this.client.set(key, value);
    }
  }
}
```

### Simulation Engine Service

The SimulationEngine orchestrates the adapters and caching:

```typescript
class SimulationEngine {
  private activeSimulations: Map<string, boolean> = new Map();

  constructor(
    private llmAdapter: ILLMAdapter,
    private cacheAdapter: ICacheAdapter
  ) {}

  async startSimulation(ws: ServerWebSocket<WebSocketData>, request: SimulationRequest) {
    const simulationId = ws.data.simulationId;
    this.activeSimulations.set(simulationId, true);

    const cacheKey = this.generateCacheKey(request);
    const cached = await this.cacheAdapter.get(cacheKey);
    
    if (cached) {
      ws.send(JSON.stringify({
        type: 'SIMULATION_COMPLETE',
        payload: JSON.parse(cached)
      }));
      return;
    }

    try {
      await this.llmAdapter.streamChat(ws, request);
    } catch (error) {
      ws.send(JSON.stringify({
        type: 'SIMULATION_ERROR',
        payload: { error: error.message }
      }));
    } finally {
      this.activeSimulations.delete(simulationId);
    }
  }

  stopSimulation(simulationId: string) {
    this.activeSimulations.delete(simulationId);
  }

  isSimulationActive(simulationId: string): boolean {
    return this.activeSimulations.has(simulationId);
  }
}
```

## Usage Example

```typescript
// Server setup
const app = new Hono();
const engine = new SimulationEngine(
  new OllamaAdapter('https://ai.newwave.mw'),
  new RedisCache()
);
const wsServer = new WebSocketServer(engine, app);

// Start the server
serve({
  fetch: app.fetch,
  port: 8787
});

// Client usage
const ws = new WebSocket('ws://localhost:8787/simulation');

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  switch (message.type) {
    case 'CONNECTED':
      console.log('Connected:', message.payload.sessionId);
      break;
    case 'SIMULATION_UPDATE':
      console.log('Update:', message.payload.content);
      break;
    case 'SIMULATION_COMPLETE':
      console.log('Simulation complete!');
      break;
    case 'SIMULATION_ERROR':
      console.error('Error:', message.payload.error);
      break;
  }
};

// Start a simulation
ws.send(JSON.stringify({
  type: 'START_SIMULATION',
  payload: {
    prompt: "Explain the impact of interest rates on small businesses"
  }
}));
```

## Environment Configuration

Required environment variables:

```bash
OLLAMA_URL=https://ai.newwave.mw
REDIS_URL=redis://localhost:6379
MODEL_NAME=llama2
CACHE_TTL=3600
WS_PORT=8787
```

## Testing Strategy

Following TDD principles, implement tests for:

1. Adapter implementations
2. Caching behavior
3. Streaming responses
4. Error handling
5. Integration tests

Example test structure:

```typescript
describe('SimulationEngine', () => {
  it('should stream responses from LLM', async () => {
    const engine = new SimulationEngine(
      new MockLLMAdapter(),
      new MockTransformerAdapter(),
      new MockCacheAdapter()
    );

    const responses = [];
    for await (const response of engine.streamSimulation({
      prompt: 'test prompt'
    })) {
      responses.push(response);
    }

    expect(responses).toHaveLength(3); // Example stream chunks
    expect(responses[0].content).toBeDefined();
  });
});
```