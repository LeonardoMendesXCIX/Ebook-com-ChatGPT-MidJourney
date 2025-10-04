Frontend local dev

Instale dependências e rode o dev server:

```powershell
cd frontend
npm install
npm run dev -- --host
```

Por padrão o frontend usa proxy para `/api` para o backend quando em produção com docker-compose.
