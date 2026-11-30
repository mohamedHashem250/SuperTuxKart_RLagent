"""Live agent camera with race map and telemetry for training and testing."""

import numpy as np
import pygame


class RaceDashboard:
    PANEL_WIDTH = 360
    AGENT_COLOR = (255, 210, 66)
    BOT_COLORS = ((77, 202, 235), (248, 116, 160))

    def __init__(self, width, height, track, difficulty=0):
        pygame.display.init()
        pygame.font.init()
        self.width = width
        self.height = height
        self.difficulty = difficulty
        self.screen = pygame.display.set_mode((width + self.PANEL_WIDTH, height))
        pygame.display.set_caption("SuperTuxKart | RL Agent")
        self.title_font = pygame.font.Font(None, 32)
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 20)
        self.clock = pygame.time.Clock()

        self.map_rect = pygame.Rect(width + 18, 85, self.PANEL_WIDTH - 36, 300)
        nodes = np.asarray(track.path_nodes, dtype=np.float32)
        self.centers = nodes.mean(axis=1)[:, (0, 2)]
        minimum = self.centers.min(axis=0)
        maximum = self.centers.max(axis=0)
        span = np.maximum(maximum - minimum, 1.0)
        self.map_scale = min((self.map_rect.width - 32) / span[0],
                             (self.map_rect.height - 32) / span[1])
        self.map_minimum = minimum
        self.map_offset = np.array([
            self.map_rect.centerx - span[0] * self.map_scale / 2,
            self.map_rect.centery + span[1] * self.map_scale / 2,
        ])
        self.track_surface = pygame.Surface(self.map_rect.size)
        self.track_surface.fill((21, 31, 48))
        for index, successors in enumerate(track.successors):
            for successor in successors:
                start = self.map_point(self.centers[index])
                end = self.map_point(self.centers[successor])
                pygame.draw.line(self.track_surface, (94, 118, 148),
                                 (start[0] - self.map_rect.x, start[1] - self.map_rect.y),
                                 (end[0] - self.map_rect.x, end[1] - self.map_rect.y), 3)
        finish_index = int(np.argmin(np.asarray(track.path_distance)[:, 0]))
        finish = self.map_point(self.centers[finish_index])
        local_finish = (finish[0] - self.map_rect.x, finish[1] - self.map_rect.y)
        pygame.draw.circle(self.track_surface, (245, 248, 252), local_finish, 7)
        pygame.draw.circle(self.track_surface, (21, 31, 48), local_finish, 3)

    def map_point(self, position):
        x, z = (position[0], position[2]) if len(position) == 3 else position
        return (int(self.map_offset[0] + (x - self.map_minimum[0]) * self.map_scale),
                int(self.map_offset[1] - (z - self.map_minimum[1]) * self.map_scale))

    def text(self, message, x, y, color=(236, 242, 250), font=None):
        surface = (font or self.font).render(message, True, color)
        self.screen.blit(surface, (x, y))

    def update(self, frame, race, steering=0.0):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

        self.screen.fill((15, 23, 37))
        image = pygame.image.frombuffer(frame.tobytes(), (self.width, self.height), "RGB")
        self.screen.blit(image, (0, 0))
        badge = pygame.Surface((180, 42), pygame.SRCALPHA)
        badge.fill((12, 20, 31, 190))
        self.screen.blit(badge, (self.width // 2 - 90, 10))
        self.text("RL AGENT", self.width // 2 - 68, 17,
                  self.AGENT_COLOR, self.title_font)

        panel_x = self.width + 18
        self.text("USA RACE", panel_x, 20, font=self.title_font)
        level = ("Easy", "Medium", "Hard")[self.difficulty]

        self.text(f"Track map · {level} AI", panel_x, 57,
                  (155, 176, 201), self.small_font)
        self.screen.blit(self.track_surface, self.map_rect.topleft)
        pygame.draw.rect(self.screen, (85, 105, 132), self.map_rect, 1)

        karts = race.world.karts
        progress = race.progress
        agent_index = race.kart_ix
        bot_indices = [index for index in range(len(karts)) if index != agent_index]
        colors = {agent_index: self.AGENT_COLOR}
        colors.update({index: self.BOT_COLORS[bot_number % len(self.BOT_COLORS)]
                       for bot_number, index in enumerate(bot_indices)})
        for index, kart in enumerate(karts):
            point = self.map_point(kart.location)
            color = colors[index]
            pygame.draw.circle(self.screen, (13, 22, 34), point, 9)
            pygame.draw.circle(self.screen, color, point, 7)
            self.text("A" if index == agent_index else str(bot_indices.index(index) + 1),
                      point[0] + 9, point[1] - 10, color, self.small_font)

        total_distance = race.track.length * race.laps
        agent = karts[agent_index]
        remaining = max(0.0, total_distance - progress[agent_index])
        self.text("RL Agent · Tux", panel_x, 397, self.AGENT_COLOR, self.title_font)
        self.text(f"Position: {agent.position}/{len(karts)}", panel_x, 433)
        self.text(f"To finish: {remaining:.0f} m", panel_x, 458)
        self.text(f"Speed: {abs(agent.speed) * 3.6:.0f} km/h", panel_x, 483)
        self.text(f"Steering: {steering:+.2f}  (-1 left, +1 right)",
                  panel_x, 508, font=self.small_font)
        bar = pygame.Rect(panel_x, 537, self.PANEL_WIDTH - 36, 12)
        pygame.draw.rect(self.screen, (51, 65, 84), bar)
        fraction = min(max(progress[agent_index] / total_distance, 0.0), 1.0)
        pygame.draw.rect(self.screen, self.AGENT_COLOR,
                         (bar.x, bar.y, int(bar.width * fraction), bar.height))

        for bot_number, index in enumerate(bot_indices):
            y = 566 + bot_number * 70
            color = colors[index]
            kart_type = karts[index].kart_type
            name = "Sara" if kart_type == "sara_the_racer" else kart_type.replace("_", " ").title()
            pygame.draw.circle(self.screen, color, (panel_x + 7, y + 10), 6)
            self.text(name, panel_x + 22, y, color)
            gap = progress[index] - progress[agent_index]
            direction = "ahead" if gap > 0 else "behind"
            direct = np.linalg.norm(karts[index].location - agent.location)
            self.text(f"{abs(gap):.0f} m {direction} · {direct:.0f} m direct",
                      panel_x, y + 30, (180, 198, 219), self.small_font)

        pygame.display.flip()
        self.clock.tick(30)
        return True

    def close(self):
        pygame.quit()
