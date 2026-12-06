from app.api.v1 import stations, vehicles

api_router = stations.router
api_router.include_router(vehicles.router)
