// Test the actual Chapter 15 function against an in-memory motor driver.
use std::time::{Duration, Instant};
enum Health {
    Ready,
    Degraded(&'static str),
}
#[derive(Debug, PartialEq)]
enum Mode {
    Running,
    SafeStop,
}
#[derive(Debug, PartialEq)]
enum DriverError {
    Degraded(&'static str),
    Read,
    Stop,
}
trait Driver {
    fn health(&self) -> Result<Health, DriverError>;
    fn safe_stop(&mut self) -> Result<(), DriverError>;
}
include!("../../reference/watchdog.rs");

#[derive(Default)]
struct Fake {
    stop_count: u32,
    read_error: bool,
    stop_error: bool,
    degraded: bool,
}
impl Driver for Fake {
    fn health(&self) -> Result<Health, DriverError> {
        if self.read_error {
            Err(DriverError::Read)
        } else if self.degraded {
            Ok(Health::Degraded("thermal"))
        } else {
            Ok(Health::Ready)
        }
    }
    fn safe_stop(&mut self) -> Result<(), DriverError> {
        self.stop_count += 1;
        if self.stop_error {
            Err(DriverError::Stop)
        } else {
            Ok(())
        }
    }
}

#[test]
fn heartbeat_and_driver_faults() {
    let mut driver = Fake::default();
    let start = Instant::now();
    let limit = Duration::from_millis(100);
    let deadline = start + limit;
    assert_eq!(tick(&mut driver, start, deadline, limit), Ok(Mode::Running));
    assert_eq!(driver.stop_count, 0);
    let late = deadline + Duration::from_millis(1);
    assert_eq!(tick(&mut driver, start, late, limit), Ok(Mode::SafeStop));
    driver.degraded = true;
    assert_eq!(
        tick(&mut driver, start, start, limit),
        Err(DriverError::Degraded("thermal"))
    );
    driver.read_error = true;
    assert_eq!(
        tick(&mut driver, start, start, limit),
        Err(DriverError::Read)
    );
    driver.stop_error = true;
    assert_eq!(
        tick(&mut driver, start, start, limit),
        Err(DriverError::Stop)
    );
    assert_eq!(driver.stop_count, 4);
}
