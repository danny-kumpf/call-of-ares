from call_of_ares.graphics.OutlinedBox import OutlinedBox
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame


class BoxWithText(OutlinedBox):
    """
    Outlined box that contains a single line of centered text
    """
    def __init__(self, grm, size, color, text, text_sz, text_clr, border_w=4,
                 border_clr=(0, 0, 0), game_obj=None):
        super().__init__(
            grm,
            size,
            color,
            border_w=border_w,
            border_clr=border_clr
        )
        self.game_obj = game_obj

        # Constants
        self.TEXT_COLOR = text_clr  # white
        self.TEXT_HEIGHT = text_sz
        self.FONT = pygame.font.Font(None, self.TEXT_HEIGHT)

        self.text = text
        self.set_text(text)

    def set_text(self, text):
        self.base_image = self.get_empty_image()
        self.text = text
        text_surface = self.FONT.render("%s" % self.text,
                                        True,
                                        self.TEXT_COLOR,
                                        self.BOX_BKG_CLR).convert()
        inner_sz = (self.size[0] - 2 * self.BORDER_WIDTH - 2,
                    self.size[1] - 2 * self.BORDER_WIDTH - 2)
        text_rect = text_surface.get_rect()
        if text_rect[2] > inner_sz[0] or text_rect[3] > inner_sz[1]:
            # Scale the text down
            text_rect[2:] = self.scale_text(text_rect, inner_sz)
            text_surface = pygame.transform.scale(
                text_surface,
                text_rect[2:]
            )
        self.base_image.blit(
            text_surface,
            self.center_outer_inner(self.size, text_rect[2:])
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


def multiLineSurface(string: str, font: pygame.font.Font, rect: pygame.rect.Rect,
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
    Failure - raises a TextRectException if the text won't fit onto the surface.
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
                if font.size(word)[0] >= rect.width:
                    raise TextRectException("The word " + word + " is too long to fit in the rect passed.")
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
        if accumulatedHeight + font.size(line)[1] >= rect.height:
            raise TextRectException("Once word-wrapped, the text string was too tall to fit in the rect.")
        if line != "":
            tempSurface = font.render(line, True, fontColour)
        if justification == 0:
            surface.blit(tempSurface, (0, accumulatedHeight))
        elif justification == 1:
            surface.blit(tempSurface, ((rect.width - tempSurface.get_width()) / 2, accumulatedHeight))
        elif justification == 2:
            surface.blit(tempSurface, (rect.width - tempSurface.get_width(), accumulatedHeight))
        else:
            raise TextRectException("Invalid justification argument: " + str(justification))
        accumulatedHeight += font.size(line)[1]
    return surface


class TextRectException:
    def __init__(self, message=None):
        self.message = message

    def __str__(self):
        return self.message
