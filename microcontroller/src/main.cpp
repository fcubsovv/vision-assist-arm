#include <Arduino.h>
#include <HardwareSerial.h>
#include <sstream>
#include <utility>

class Stepper {
public:
    uint8_t step_pin;
    uint8_t dir_pin;
    int32_t steps;
    uint16_t sps;
    uint8_t micro_step;
    double_t reducer;
    uint16_t dt;
    uint16_t task_steps = 0;
    uint64_t last_action = 0;
    bool clockwise = true;
    bool infinity_moving = false;
    bool state = false;

    Stepper(const uint8_t stepPin, const uint8_t dirPin, const uint16_t sps, const uint16_t microStep = 1,
            const double_t reducer = 1, const uint8_t initialSteps = 0)
        : step_pin(stepPin), dir_pin(dirPin), steps(initialSteps), sps(sps), micro_step(microStep), reducer(reducer) {
        dt = get_dt();
        pinMode(stepPin, OUTPUT);
        pinMode(dirPin, OUTPUT);
    }

    uint16_t get_dt() const {
        return sps_to_dt(this->sps);
    }

    uint16_t get_angle() const {
        return steps_to_angle(this->steps);
    }

    uint16_t get_multiply() const {
        return static_cast<uint16_t>(micro_step * reducer);
    }

    void recalculate(const uint16_t sps) {
        this->sps = sps;
        dt = get_dt();
    }

    int32_t angle_to_steps(const uint16_t angle) const {
        return map(angle, 0, 360, 0, get_multiply() * 200);
    }

    uint16_t steps_to_angle(const int32_t steps) const {
        return map(steps, 0, get_multiply() * 200, 0, 360);
    }

    static uint16_t sps_to_dt(const uint16_t sps) {
        return 1000000 / sps / 2;
    }

    void turn_for_steps(const uint64_t steps, const bool clockwise = true) {
        infinity_moving = false;
        task_steps = steps * 2;
        digitalWrite(dir_pin, clockwise);
    }

    void start_infinity_moving(const bool clockwise = true) {
        task_steps = 0;
        this->clockwise = clockwise;
        digitalWrite(dir_pin, clockwise);
        infinity_moving = true;
    }


    void tick() {
        if ((task_steps > 0 || infinity_moving) && micros() - last_action >= dt) {
            state = !state;
            steps += state ? (clockwise ? 1 : -1) : 0;
            if (steps < 0) {
                steps = steps + get_multiply() * 200;
            }
            steps = steps % (get_multiply() * 200);
            digitalWrite(step_pin, state);

            task_steps--;
            last_action = micros();
        }
    }
};


HardwareSerial RaspberryPort(2);

Stepper steppers[] = {
    Stepper(2, 4, 100, 8, 9.5)
};

enum Task { ANGLE_MOVE, INFINITY_MOVE, GET_ANGLE };

class Command {
public:
    String ids;
    uint16_t angle;
    uint16_t aps;
    bool clockwise = true;
    Task task;

    Command(String ids, const Task task, const uint16_t aps = -1,
            const uint16_t clockwise = true, const uint16_t angle = -1)
        : ids(std::move(ids)), angle(angle), aps(aps), clockwise(clockwise), task(task) {
    }

    static Command parse_command(const String &input) {
        Serial.println(input);
        switch (input[0]) {
            case 'g':
                return parse_get_angle_command(input.substring(1, input.length()));
            case 'i':
                return parse_infinity_move_command(input.substring(1, input.length()));
            case 'a':
                return parse_move_to_angle_command(input.substring(1, input.length()));
            default:
                return {"0", GET_ANGLE};
        }
    }

    void execute() {
        switch (task) {
            case GET_ANGLE:
                uint16_t angle = steppers[ids[0] - '0'].get_angle();
                RaspberryPort.write((angle >> 8) & 0xFF);
                RaspberryPort.write(angle & 0xFF);
                break;
            case INFINITY_MOVE:
                for (const char i: ids) {
                    steppers[i - '0'].recalculate(steppers[i - '0'].angle_to_steps(aps));
                    steppers[i - '0'].start_infinity_moving(!clockwise);
                }
                break;
            case ANGLE_MOVE:
                for (const char i: ids) {
                    steppers[i - '0'].recalculate(steppers[i - '0'].angle_to_steps(aps));
                    steppers[i - '0'].turn_for_steps(steppers[i - '0'].angle_to_steps(angle), !clockwise);;
                }
                break;
        }
    }

private:
    static Command parse_get_angle_command(const String &input) {
        return {input, GET_ANGLE};
    }

    static Command parse_infinity_move_command(const String &input) {
        const int limiters[] = {input.indexOf('a'), input.indexOf('c')};
        Serial.println(input[limiters[1] + 1] == '1');
        Serial.println(input);
        Serial.println(input[6]);
        return {
            input.substring(0, limiters[0]),
            INFINITY_MOVE,
            static_cast<uint16_t>(input.substring(limiters[0] + 1, limiters[1]).toInt()),
            input[limiters[1] + 1] == '1'
        };
    }

    static Command parse_move_to_angle_command(const String &input) {
        const int limiters[] = {input.indexOf('b'), input.indexOf('a'), input.indexOf('c')};
        return {
            input.substring(0, limiters[0]),
            ANGLE_MOVE,
            static_cast<uint16_t>(input.substring(limiters[1] + 1, limiters[2]).toInt()),
            input[limiters[2] + 1] == '1',
            static_cast<uint16_t>(input.substring(limiters[0] + 1, limiters[1]).toInt())
        };
    }
};


void setup() {
    Serial.begin(921600);
    RaspberryPort.begin(115200, SERIAL_8N1, 16, 17);

    // steppers[0].start_infinity_moving(true);
}

String curr;

void loop() {
    if (RaspberryPort.available()) {
        const char c = RaspberryPort.read();

        if (c != 'e') {
            curr += c;
        } else if (curr[0] == 'g') {
            RaspberryPort.write(steppers[curr[1] - '0'].get_angle());
        } else {
            Command::parse_command(curr).execute();
            curr = "";
        }
    }

    for (Stepper &stepper: steppers) {
        stepper.tick();
    }
}
