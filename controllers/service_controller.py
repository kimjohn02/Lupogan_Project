from models.service import ServiceJob, Service
from database.db import get_session
from datetime import datetime


def get_all_service_jobs():
    session = get_session()
    try:
        jobs = session.query(ServiceJob).order_by(ServiceJob.date_in.desc()).all()
        session.expunge_all()
        return jobs
    finally:
        session.close()


def get_all_services():
    session = get_session()
    try:
        services = session.query(Service).all()
        session.expunge_all()
        return services
    finally:
        session.close()


def create_service_job(customer_id, technician, device_description,
                        issue, diagnosis=None, cost=0.0, status="Pending",
                        notes="", parts_used=""):
    session = get_session()
    try:
        job = ServiceJob(
            customer_id=customer_id or None,
            technician=technician,
            device_description=device_description,
            issue=issue,
            diagnosis=diagnosis or None,
            cost=cost,
            notes=notes,
            parts_used=parts_used or None,
            status=status,
            date_in=datetime.now()
        )
        session.add(job)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def update_service_job(job_id, data: dict):
    session = get_session()
    try:
        job = session.query(ServiceJob).get(job_id)
        if job:
            for k, v in data.items():
                setattr(job, k, v)
            if data.get("status") in ("Completed", "Released") and not job.date_out:
                job.date_out = datetime.now()
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def delete_service_job(job_id):
    session = get_session()
    try:
        job = session.query(ServiceJob).get(job_id)
        if job:
            session.delete(job)
            session.commit()
    finally:
        session.close()


def add_service(name, description, price, duration_hours=1.0):
    session = get_session()
    try:
        service = Service(name=name, description=description,
                          price=price, duration_hours=duration_hours)
        session.add(service)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def update_service(service_id, data: dict):
    session = get_session()
    try:
        service = session.query(Service).get(service_id)
        if service:
            for k, v in data.items():
                setattr(service, k, v)
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def delete_service(service_id):
    session = get_session()
    try:
        service = session.query(Service).get(service_id)
        if service:
            session.delete(service)
            session.commit()
    finally:
        session.close()


def get_service_job_by_id(job_id):
    """Returns a single ServiceJob by ID, or None."""
    session = get_session()
    try:
        job = session.query(ServiceJob).get(job_id)
        if job:
            session.expunge(job)
        return job
    finally:
        session.close()


def get_service_jobs_by_status(status=None):
    """Returns all jobs, optionally filtered by a specific status string."""
    session = get_session()
    try:
        q = session.query(ServiceJob).order_by(ServiceJob.date_in.desc())
        if status and status != "all":
            q = q.filter(ServiceJob.status == status)
        jobs = q.all()
        session.expunge_all()
        return jobs
    finally:
        session.close()


def get_active_service_jobs():
    """Returns jobs with Pending or In Progress status."""
    session = get_session()
    try:
        jobs = session.query(ServiceJob).filter(
            ServiceJob.status.in_(["Pending", "In Progress"])
        ).order_by(ServiceJob.date_in.desc()).all()
        session.expunge_all()
        return jobs
    finally:
        session.close()


def get_service_job_status_counts():
    """Returns {status: count} dict for all known statuses."""
    session = get_session()
    try:
        jobs = session.query(ServiceJob).all()
        session.expunge_all()
        counts = {"Pending": 0, "In Progress": 0, "Completed": 0, "Released": 0, "Cancelled": 0}
        for j in jobs:
            if j.status in counts:
                counts[j.status] += 1
        return counts
    finally:
        session.close()


def get_service_jobs_by_date_range(start_date, end_date):
    """Returns jobs whose date_in falls within [start_date, end_date]."""
    from sqlalchemy import func
    session = get_session()
    try:
        jobs = session.query(ServiceJob).filter(
            ServiceJob.date_in.isnot(None),
            func.date(ServiceJob.date_in) >= start_date,
            func.date(ServiceJob.date_in) <= end_date
        ).order_by(ServiceJob.date_in.desc()).all()
        session.expunge_all()
        return jobs
    finally:
        session.close()
