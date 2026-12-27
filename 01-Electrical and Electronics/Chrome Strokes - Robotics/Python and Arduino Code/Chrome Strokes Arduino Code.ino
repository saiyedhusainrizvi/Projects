#include <Arduino.h>
#include <string.h>
#include <stdlib.h>

// =====================================================
// CHROME STROKES - Arduino UNO + L298N + 2 DC motors
// Enter your route in ROUTE below, then upload the sketch.
// Example route: S,3,R,2,L,1,F
// =====================================================

// ---------------- ENTER YOUR PATH HERE ----------------
// Change ONLY the text inside the quotation marks.
// Format: S, number of straight segments, turn, number, turn... , F
// S is a start marker only; it does not move the robot.
char route[] = "S,3,R,2,L,1,F";
// -------------------------------------------------------

// L298N pins
#define IN1 2
#define IN2 3
#define IN3 4
#define IN4 5
#define ENA 9
#define ENB 10

// Finish indicator
#define FINISH_LED 13

// ---------------- CALIBRATION SETTINGS ----------------
// Adjust these values for your robot and competition floor.
const float SEGMENT_LENGTH_CM = 24.9;  // Length of one segment
const float MS_PER_CM = 50.0;          // Starting estimate; calibrate
const int LEFT_SPEED = 180;            // PWM: 0 to 255
const int RIGHT_SPEED = 180;           // PWM: 0 to 255
const unsigned long RIGHT_TURN_MS = 450; // Starting estimate; calibrate
const unsigned long LEFT_TURN_MS = 450;  // Starting estimate; calibrate

// -----------------------------------------------------
// MOTOR CONTROL
// -----------------------------------------------------
void stopMotors() {
  analogWrite(ENA, 0);
  analogWrite(ENB, 0);

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}

void moveForward() {
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);

  analogWrite(ENA, LEFT_SPEED);
  analogWrite(ENB, RIGHT_SPEED);
}

void turnRight90() {
  // Rotate in place. Verify direction on the actual robot.
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);

  analogWrite(ENA, LEFT_SPEED);
  analogWrite(ENB, RIGHT_SPEED);

  delay(RIGHT_TURN_MS);
  stopMotors();
  delay(200);
}

void turnLeft90() {
  // Rotate in place. Verify direction on the actual robot.
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);

  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);

  analogWrite(ENA, LEFT_SPEED);
  analogWrite(ENB, RIGHT_SPEED);

  delay(LEFT_TURN_MS);
  stopMotors();
  delay(200);
}

// -----------------------------------------------------
// DISTANCE CONTROL (TIME-BASED; NO ENCODERS)
// -----------------------------------------------------
void moveSegments(int count) {
  if (count <= 0) {
    return;
  }

  float totalDistanceCm = count * SEGMENT_LENGTH_CM;
  unsigned long movementTimeMs =
      (unsigned long)(totalDistanceCm * MS_PER_CM);

  moveForward();
  delay(movementTimeMs);
  stopMotors();
  delay(200);
}

// -----------------------------------------------------
// ROUTE VALIDATION
// Expected format: S,3,R,2,L,1,F
// -----------------------------------------------------
bool validRoute(const char *data) {
  if (data == nullptr || strlen(data) == 0) {
    return false;
  }

  // The route must begin with S and end with F.
  if (data[0] != 'S' || data[strlen(data) - 1] != 'F') {
    return false;
  }

  // Accept only digits, commas, and the route commands S/R/L/F.
  for (unsigned int i = 0; data[i] != '\0'; i++) {
    char c = data[i];

    if (!((c >= '0' && c <= '9') ||
          c == ',' || c == 'S' || c == 'R' || c == 'L' || c == 'F')) {
      return false;
    }
  }

  return true;
}

// -----------------------------------------------------
// EXECUTE ROUTE
// -----------------------------------------------------
void executeRoute(char *data) {
  if (!validRoute(data)) {
    Serial.println(F("ERROR: Invalid route. Check ROUTE at top."));
    stopMotors();
    return;
  }

  Serial.print(F("Executing route: "));
  Serial.println(data);

  char *token = strtok(data, ",");

  while (token != nullptr) {
    if (strcmp(token, "S") == 0) {
      Serial.println(F("START: Route execution begins"));
    }
    else if (token[0] >= '0' && token[0] <= '9') {
      int count = atoi(token);

      Serial.print(F("Moving segments: "));
      Serial.println(count);

      moveSegments(count);
    }
    else if (strcmp(token, "R") == 0) {
      Serial.println(F("Turning RIGHT"));
      turnRight90();
    }
    else if (strcmp(token, "L") == 0) {
      Serial.println(F("Turning LEFT"));
      turnLeft90();
    }
    else if (strcmp(token, "F") == 0) {
      stopMotors();
      digitalWrite(FINISH_LED, HIGH);
      Serial.println(F("ROUTE COMPLETED"));
      return;
    }

    token = strtok(nullptr, ",");
  }

  stopMotors();
}

// -----------------------------------------------------
// SETUP: RUN THE ROUTE ONCE AFTER POWER-UP / RESET
// -----------------------------------------------------
void setup() {
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  pinMode(ENA, OUTPUT);
  pinMode(ENB, OUTPUT);
  pinMode(FINISH_LED, OUTPUT);

  stopMotors();
  digitalWrite(FINISH_LED, LOW);

  Serial.begin(9600);
  delay(500);

  // Execute the route written in the ROUTE line above.
  executeRoute(route);
}

void loop() {
  // Nothing here: route is executed only once in setup().
}
