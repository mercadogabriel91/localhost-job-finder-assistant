FROM node:22-alpine

WORKDIR /app

COPY package.json package-lock.json* ./
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi

COPY . .

EXPOSE 5173

# Dev server for v1 (SPEC-07). Bind all interfaces for Docker port publish.
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173"]
