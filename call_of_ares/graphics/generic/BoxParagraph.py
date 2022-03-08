from call_of_ares.graphics.generic.OutlinedBox import OutlinedBox
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoxParagraph(OutlinedBox):
    """
    Outlined box that contains multiple lines of text. The object will auto-
    resize the text such that it fits in the box
    """
    def __init__(self, size, color, text, text_sz, text_clr, border_w=4,
                 border_clr=(0, 0, 0), game_obj=None):
        super().__init__(
            size,
            color,
            border_w=border_w,
            border_clr=border_clr
        )
        self.game_obj = game_obj

        # Constants
        self.TEXT_COLOR = text_clr  # white
        self.TEXT_HEIGHT = text_sz
        self.smaller_text_height = self.TEXT_HEIGHT
        self.font_path = os.path.join('graphics', 'fonts',
                                      'JetBrainsMono-Regular.ttf')
        #self.FONT = pygame.font.SysFont('couriernew', self.TEXT_HEIGHT)
        self.FONT = pygame.font.Font(self.font_path, self.TEXT_HEIGHT)
        self.text = text
        self.set_text(text)

    def set_text(self, text):
        self.base_image = self.get_empty_image()
        self.text = text

        inner_sz = (self.size[0] - 2 * self.BORDER_WIDTH - 2,
                    self.size[1] - 2 * self.BORDER_WIDTH - 2)

        self.smaller_text_height = self.TEXT_HEIGHT
        text_surface = self.multiLineSurface(
            self.text,
            self.FONT,
            pygame.Rect(0, 0, inner_sz[0], inner_sz[1]),
            fontColour=(0, 0, 0),
            BGColour=self.BOX_BKG_CLR,
            justification=0
        )
        self.base_image.blit(
            text_surface,
            (self.BORDER_WIDTH, self.BORDER_WIDTH)
        )
        self.blit(self.base_image, (0, 0))
        for p in self.parents:
            p.redraw_child(self)

    def scale_text(self, text_rect, target_sz):
        """
        Scale the graphic so that it fits into rect, without changing its aspect
        ratio, and center it in rect. Return the rect at whcih the graphic
        should be drawn relative to self.
        :param image:
        :param rect:
        :return:
        """
        scale = max(text_rect[2]/target_sz[0], text_rect[3]/target_sz[1])
        new_size = (int(text_rect[2]/scale), int(text_rect[3]/scale))
        return new_size

    def multiLineSurface(self, string: str, font: pygame.font.Font, rect: pygame.rect.Rect,
                         fontColour: tuple, BGColour: tuple, justification=0):
        """Returns a surface containing the passed text string, reformatted
        to fit within the given rect, word-wrapping as necessary. The text
        will be anti-aliased.

        Parameters
        ----------
        string - the text you wish to render. \n begins a new line.
        font - a Font object
        rect - a rect style giving the size of the surface requested.
        fontColour - a three-byte tuple of the rgb value of the
                 text color. ex (0, 0, 0) = BLACK
        BGColour - a three-byte tuple of the rgb value of the surface.
        justification - 0 (default) left-justified
                    1 horizontally centered
                    2 right-justified

        Returns
        -------
        Success - a surface object with the text rendered onto it.
        """

        finalLines = []
        requestedLines = string.splitlines()
        # Create a series of lines that will fit on the provided
        # rectangle.
        for requestedLine in requestedLines:
            if font.size(requestedLine)[0] > rect.width:
                words = requestedLine.split(' ')
                # if any of our words are too long to fit, return.
                for word in words:
                    if font.size(word)[0] >= rect.width and self.smaller_text_height > 4:
                        self.smaller_text_height -= 2
                        smaller_font = pygame.font.Font(None, self.smaller_text_height)
                        return self.multiLineSurface(string, smaller_font, rect,
                                                     fontColour, BGColour,
                                                     justification)

                # Start a new line
                accumulatedLine = ""
                for word in words:
                    testLine = accumulatedLine + word + " "
                    # Build the line while the words fit.
                    if font.size(testLine)[0] < rect.width:
                        accumulatedLine = testLine
                    else:
                        finalLines.append(accumulatedLine)
                        accumulatedLine = word + " "
                finalLines.append(accumulatedLine)
            else:
                finalLines.append(requestedLine)

        # Let's try to write the text out on the surface.
        surface = pygame.Surface(rect.size)
        surface.fill(BGColour)
        accumulatedHeight = 0
        for line in finalLines:
            if accumulatedHeight + font.size(line)[1] < rect.height:
                tempSurface = font.render(line, True, fontColour)
                if justification == 1:
                    surface.blit(tempSurface, ((rect.width - tempSurface.get_width()) / 2, accumulatedHeight))
                elif justification == 2:
                    surface.blit(tempSurface, (rect.width - tempSurface.get_width(), accumulatedHeight))
                else:  # 0 by default
                    surface.blit(tempSurface, (0, accumulatedHeight))
                accumulatedHeight += font.size(line)[1]
            elif self.smaller_text_height > 4:
                self.smaller_text_height -= 1
                smaller_font = pygame.font.Font(self.font_path,
                                                self.smaller_text_height)
                return self.multiLineSurface(string, smaller_font, rect,
                                             fontColour, BGColour,
                                             justification)
        return surface
