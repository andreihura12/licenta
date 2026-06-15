FROM node:18-alpine

WORKDIR /app

COPY ui/package*.json .

RUN npm install --no-audit --progress=false


COPY ui/ .

EXPOSE 3000

CMD ["npm", "start"]