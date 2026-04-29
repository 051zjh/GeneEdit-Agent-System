
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from . import models, database, agent_router
from worker.tasks import run_prediction_task
import uuid

app = FastAPI(title="GeneEdit Agent API")

# Create tables
models.Base.metadata.create_all(bind=database.engine)

@app.post("/submit")
async def submit_job(query: str, db: Session = Depends(database.get_db)):
    # 1. Use Agent to parse intent
    decision = agent_router.analyze_query(query)
    
    # 2. Generate task record
    job_id = str(uuid.uuid4())
    new_task = models.TaskRecord(
        id=job_id,
        task_type=decision['task_type'],
        status="PENDING",
        input_data={"sequence": decision['sequence'], "params": decision['params']}
    )
    db.add(new_task)
    db.commit()

    # 3. Dispatch to Celery Worker
    run_prediction_task.delay(job_id, decision['task_type'], decision['sequence'], decision['params'])
    
    return {"job_id": job_id, "agent_analysis": decision}

@app.get("/status/{job_id}")
async def get_status(job_id: str, db: Session = Depends(database.get_db)):
    task = db.query(models.TaskRecord).filter(models.TaskRecord.id == job_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return {
        "status": task.status,
        "result": task.result_data,
        "updated_at": task.updated_at
    }
