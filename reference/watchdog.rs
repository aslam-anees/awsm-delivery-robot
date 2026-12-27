// Chapter 15: awsm motor-driver heartbeat watchdog (sketch).

fn tick<D: Driver>(
    driver: &mut D,
    last_heartbeat: Instant,
    now: Instant,
    max_age: Duration,
) -> Result<Mode, DriverError> {
    let age = now.saturating_duration_since(last_heartbeat);
    if age > max_age {
        driver.safe_stop()?;
        return Ok(Mode::SafeStop);
    }
    match driver.health() {
        Ok(Health::Ready) => Ok(Mode::Running),
        Ok(Health::Degraded(reason)) => {
            driver.safe_stop()?;
            Err(DriverError::Degraded(reason))
        }
        Err(error) => {
            driver.safe_stop()?;
            Err(error)
        }
    }
}
