#include <bits/stdc++.h>
#include <windows.h>
#define GLUT_DISABLE_ATEXIT_HACK
#include <GL/gl.h>
#include <GL/glu.h>
#include <GL/glut.h>

float carX = 0.0f, carY = -0.8f;
float enemyY = 1.2f, enemyX = 0.0f;
int score = 0;
float enemySpeed = 0.08f;
bool gameOver = false;
bool gameStarted = false;
int menuSelection = 0;


void drawText(const char* text, float x, float y) {
    glRasterPos2f(x, y);
    for (const char* c = text; *c; c++)
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, *c);
}

std::string intToString(int num) {
    std::ostringstream oss;
    oss << num;
    return oss.str();
}

void drawRoad() {
    glColor3f(0.1f, 0.1f, 0.1f);
    glBegin(GL_QUADS);
    glVertex2f(-1.0f, -1.0f);
    glVertex2f(1.0f, -1.0f);
    glVertex2f(1.0f, 1.0f);
    glVertex2f(-1.0f, 1.0f);
    glEnd();

    glColor3f(1.0f, 1.0f, 0.0f);
    for (float y = -1.0f; y < 1.0f; y += 0.2f) {
        glBegin(GL_QUADS);
        glVertex2f(-0.02f, y);
        glVertex2f(0.02f, y);
        glVertex2f(0.02f, y + 0.1f);
        glVertex2f(-0.02f, y + 0.1f);
        glEnd();
    }
}


void drawCar(float x, float y, float r, float g, float b) {
    glColor3f(r, g, b);
    glBegin(GL_QUADS);
    glVertex2f(x - 0.08f, y - 0.04f);
    glVertex2f(x + 0.08f, y - 0.04f);
    glVertex2f(x + 0.08f, y + 0.08f);
    glVertex2f(x - 0.08f, y + 0.08f);
    glEnd();

    glColor3f(0.8f, 0.8f, 0.8f);
    glBegin(GL_QUADS);
    glVertex2f(x - 0.06f, y + 0.08f);
    glVertex2f(x + 0.06f, y + 0.08f);
    glVertex2f(x + 0.06f, y + 0.12f);
    glVertex2f(x - 0.06f, y + 0.12f);
    glEnd();

    glColor3f(0.1f, 0.1f, 0.1f);
    glBegin(GL_QUADS);
    glVertex2f(x - 0.04f, y + 0.09f);
    glVertex2f(x + 0.04f, y + 0.09f);
    glVertex2f(x + 0.04f, y + 0.11f);
    glVertex2f(x - 0.04f, y + 0.11f);
    glEnd();

    glColor3f(0.1f, 0.1f, 0.1f);
    float wheelRadius = 0.015f;
    for (int i = 0; i < 360; i += 10) {
        float theta = i * 3.1416f / 180.0f;
        float nextTheta = (i + 10) * 3.1416f / 180.0f;
        glBegin(GL_TRIANGLES);
        glVertex2f(x - 0.06f, y - 0.05f);
        glVertex2f(x - 0.06f + cos(theta) * wheelRadius, y - 0.05f + sin(theta) * wheelRadius);
        glVertex2f(x - 0.06f + cos(nextTheta) * wheelRadius, y - 0.05f + sin(nextTheta) * wheelRadius);
        glEnd();

        glBegin(GL_TRIANGLES);
        glVertex2f(x + 0.06f, y - 0.05f);
        glVertex2f(x + 0.06f + cos(theta) * wheelRadius, y - 0.05f + sin(theta) * wheelRadius);
        glVertex2f(x + 0.06f + cos(nextTheta) * wheelRadius, y - 0.05f + sin(nextTheta) * wheelRadius);
        glEnd();
    }
}


void resetGame() {
    gameOver = false;
    score = 0;
    enemySpeed = 0.08f;
    carX = 0.0f;
    carY = -0.8f;
    enemyY = 1.2f;
    enemyX = 0.0f;
    gameStarted = true;
    glutPostRedisplay();
}


void display() {
    glClear(GL_COLOR_BUFFER_BIT);
    glLoadIdentity();

    drawRoad();

    if (!gameStarted) {
        glColor3f(1, 1, 1);
        drawText("Obstacle Avoiding - Extreme Mode", -0.4f, 0.6f);
        drawText(menuSelection == 0 ? "> Start Game" : "  Start Game", -0.2f, 0.2f);
        drawText(menuSelection == 1 ? "> Exit" : "  Exit", -0.2f, -0.2f);
        glutSwapBuffers();
        return;
    }

    if (gameOver) {
        glColor3f(1, 0, 0);
        drawText("Game Over!", -0.2f, 0.3f);
        drawText(("Score: " + intToString(score)).c_str(), -0.2f, 0.1f);
        drawText(menuSelection == 0 ? "> Restart Game" : "  Restart Game", -0.2f, -0.1f);
        drawText(menuSelection == 1 ? "> Exit" : "  Exit", -0.2f, -0.3f);
        glutSwapBuffers();
        return;
    }

    drawCar(carX, carY, 0.0f, 1.0f, 0.0f);
    drawCar(enemyX, enemyY, 1.0f, 0.0f, 0.0f);

    glColor3f(1, 1, 1);
    drawText(("Score: " + intToString(score)).c_str(), -0.95f, 0.9f);

    glutSwapBuffers();
}

// Timer
void update(int value) {
    if (!gameStarted || gameOver) return;

    enemyY -= enemySpeed;

    if (enemyY < -1.0f) {
        enemyY = 1.2f;
        enemyX = ((rand() % 5) - 2) * 0.5f;
        score++;
        if (enemySpeed < 0.25f) enemySpeed += 0.015f;
    }

    if (fabs(carX - enemyX) < 0.14f && fabs(carY - enemyY) < 0.12f) {
        gameOver = true;
    }

    glutPostRedisplay();
    glutTimerFunc(100, update, 0);
}


void keyboardSpecial(int key, int, int) {
    if (gameOver || !gameStarted) {
        if (key == GLUT_KEY_UP) {
            menuSelection = (menuSelection + 1) % 2;
        } else if (key == GLUT_KEY_DOWN) {
            menuSelection = (menuSelection + 1) % 2;
        }
        glutPostRedisplay();
        return;
    }

    if (key == GLUT_KEY_LEFT && carX > -0.8f) carX -= 0.2f;
    if (key == GLUT_KEY_RIGHT && carX < 0.8f) carX += 0.2f;
    if (key == GLUT_KEY_UP && carY < 0.8f) carY += 0.2f;
    if (key == GLUT_KEY_DOWN && carY > -0.8f) carY -= 0.2f;

    glutPostRedisplay();
}


void keyboardNormal(unsigned char key, int, int) {
    if ((gameOver || !gameStarted) && key == 13) {
        if (menuSelection == 0) {
            resetGame();
            glutTimerFunc(100, update, 0);
        } else {
            exit(0);
        }
    }
}


void init() {
    glClearColor(0, 0, 0, 1);
    gluOrtho2D(-1, 1, -1, 1);
}


int main(int argc, char** argv) {
    glutInit(&argc, argv);
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB);
    glutInitWindowSize(700, 600);
    glutCreateWindow("Obstacle Avoiding - Extreme Mode");

    init();

    glutDisplayFunc(display);
    glutSpecialFunc(keyboardSpecial);
    glutKeyboardFunc(keyboardNormal);
    glutTimerFunc(100, update, 0);

    glutMainLoop();
    return 0;
}

