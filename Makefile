.PHONY: up seed down test

up:      ## Build and start the API (:8000) and UI (:5173)
	docker compose up --build -d

seed:    ## Fill the running stack with demo deals, an IC memo and demo users
	python3 deals_processor/scripts/seed_demo.py

down:    ## Stop the stack
	docker compose down

test:    ## Backend tests, UI lint and build
	cd deals_processor && pytest -q
	cd deal-pipeline-ui && npm run lint && npm run build
